import json
import runpy
import traceback
from typing import Any, Dict, Iterable, List, Tuple

from openai import OpenAI
from pydantic import BaseModel

###############################################################################
# Pydantic models that mirror the LLM response schema
###############################################################################

class GradedProblem(BaseModel):
    earned_points: int
    feedback_and_grade_justification: str

class GradedAssignment(BaseModel):
    grade: int
    overall_comments: str
    graded_problems: List[GradedProblem]


###############################################################################
# Main grader
###############################################################################

class Grader:
    """LLM-backed autograder.

    Parameters
    ----------
    client
        An initialised ``openai.OpenAI`` client.
    assignment
        Output of *ProblemParser*: ``{"instructions": str, "problems": [...]}``.
    rubric
        Mapping ``aspect -> weight`` where weights sum to **1.0**.
    tests
        Optional mapping ``problem_key -> (func_name, test_cases)`` where
        *test_cases* is an iterable of ``(args_tuple, expected_result)``.
    model_to_use
        OpenAI model name; defaults to *o4-mini-2025-04-16*.
    """

    _PROBLEM_TMPL = (
        "\nPROBLEM {index}:\n"
        "WORTH: {worth}\n"
        "DESCRIPTION: {description}\n"
        "EXAMPLES: {examples}\n"
    )

    _PROMPT_TMPL = (
        "Homework Assignment:\n{assignment}\n\n"
        "Student Submission:\n{submission}\n\n"
        "Tests (applicable problems only):\n{testing}\n"
    )

    def __init__(
        self,
        client: OpenAI,
        assignment: Dict[str, Any],
        rubric: Dict[str, float],
        # prob(func_name(test1(), test2(), ...), func_name(test1(), test2(), ...), func_name(test1(), test2(), ...), ...)
        tests: Dict[str, Tuple[str, Iterable[Tuple[Tuple[Any, ...], Any]]]] | None = None,
        *,
        model_to_use: str | None = None,
    ) -> None:

        self._client = client
        self._model = model_to_use or "o4-mini-2025-04-16"

        if abs(sum(rubric.values())) != 1:
            raise ValueError("Rubric weights must add up to 1.0")
        self._rubric = rubric

        self._assignment_payload = self._compose_assignment(assignment)
        self._tests = tests or {}

    # ------------------------------------------------------------------
    # INTERNAL USE
    # ------------------------------------------------------------------

    @classmethod
    def _compose_assignment(cls, assignment: Dict[str, Any]) -> str:
        """Return a clean assignment string for the prompt."""
        instructions = assignment.get("instructions", "").strip()
        blocks: List[str] = [instructions]
        for i, prob in enumerate(assignment.get("problems", []), 1):
            blocks.append(cls._PROBLEM_TMPL.format(index=i, **prob)) # note: each prob has worth, description, examples fields
        return "\n".join(blocks).strip()

    # ..................................................................
    # test runner – I intentionally left it simple but wrapped
    # in try/except so any student error is captured and
    # embedded in the prompt.
    # ..................................................................

    def _run_single_problem(
        self,
        problem_key: str,
        submission_path: str,
    ) -> str:
        """Run all test cases for *problem_key* and return a report string."""
        func_name, test_cases = self._tests[problem_key]
        report_lines = [f"{problem_key} ({func_name})"]

        try:
            globals_dict = runpy.run_path(submission_path) # execute the code down the path and capture the globals OR the traceback
            func = globals_dict[func_name] # retrieve the function to be tested from the globals dict
        except Exception as exc:
            tb = traceback.format_exc() # format the traceback
            report_lines.append("IMPORT-ERROR\n" + tb) # add it to the report
            return "\n".join(report_lines) # return the report

        # if the code was executed successfully, then:
        for idx, (args, expected) in enumerate(test_cases, 1):
            try:
                received = func(*args) # run the func being tested on the test-input
                passed = received == expected # compare the received output againsts the expected output
            except Exception as exc: # if the execution fails, the test was failed and the exception will be caught
                passed = False
                received = f"EXCEPTION → {exc!r}"

            status = "PASSED" if passed else "FAILED"
            report_lines.append(
                f"TEST {idx}: {func_name}{args} → {received} | EXPECTED {expected} | {status}"
            )

        return "\n".join(report_lines)

    def _run_all_tests(self, submission_path: str) -> str:
        if not self._tests:
            return "(no tests provided)"
        reports = [ # generate test reports for all the functions to be tested
            self._run_single_problem(p_key, submission_path)
            for p_key in self._tests.keys()
        ]
        return "\n\n".join(reports)

    # put the prompt together
    def _build_prompt(self, submission_path: str) -> str:
        with open(submission_path, "r") as file:
            code_text = file.read()
        tests_report = self._run_all_tests(submission_path)

        return self._PROMPT_TMPL.format(
            assignment=self._assignment_payload,
            submission=code_text,
            testing=tests_report,
        )

    # ------------------------------------------------------------------
    # PUBLIC USE
    # ------------------------------------------------------------------

    def grade(self, submission_path: str) -> GradedAssignment:
        """Return a real *GradedAssignment* instance for *submission_path*."""
        user_prompt = self._build_prompt(submission_path)

        system_prompt = (
            "You are a programming-assignment grader.  "
            "Each problem has a field `WORTH: X` (in points), and the total grade is out of 100.  "
            "Use the following rubric (JSON) to guide how you allocate each problem's points:\n"
            + json.dumps(self._rubric, indent=2)
            + "\n\n"
            "For each problem:\n"
            "  1. Review the test results and code.\n"
            "  2. Assign `earned_points` as an integer between 0 and that problem's WORTH.\n"
            "  3. Provide a `feedback_and_grade_justification` explaining exactly how many points were given and why.\n"
            "Finally, compute `grade` = sum of all earned_points (should be ≤100), "
            "and add `overall_comments` summarizing the submission.\n"
            "Return a JSON matching the GradedAssignment schema."
        )

        parsed = self._client.beta.chat.completions.parse(
            model=self._model,
            messages=[
                {"role": "system",  "content": system_prompt},
                {"role": "user",    "content": user_prompt},
            ],
            response_format=GradedAssignment,
        )

        if isinstance(parsed, GradedAssignment):
            return parsed
        if hasattr(parsed, "response") and isinstance(parsed.response, GradedAssignment):
            return parsed.response 
        raw = parsed.choices[0].message.content
        return GradedAssignment.model_validate_json(raw)