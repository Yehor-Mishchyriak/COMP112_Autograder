import os
from typing import Dict, Iterable, Tuple

from openai import OpenAI

from _problem_parser import ProblemParser, Assignment
from _grader import Grader, GradedAssignment
from _reporter import Reporter

###############################################################################
# AutoGrader – PUBLIC API
###############################################################################

class AutoGrader:
    """High-level orchestrator.

    Steps:
    1. Parse *assignment_pdf* → `Assignment`.
    2. For each student *.py* file, run tests + LLM grading → `GradedAssignment`.
    3. Produce a polished PDF report via `Reporter`.
    """

    def __init__(
        self,
        client: OpenAI,
        assignment_pdf_path: str,
        rubric: Dict[str, float],
        tests: Dict[str, Tuple[str, Iterable[Tuple[Tuple, object]]]] | None = None,
        *,
        parsing_model: str | None = None,
        gradinng_model: str | None = None,
        reporting_model: str | None = None,
    ) -> None:
        self._client = client
        self._parsing_model = parsing_model or "o4-mini-2025-04-16"
        self._gradinng_model = gradinng_model or "o4-mini-2025-04-16"
        self._reporting_model = reporting_model or "gpt-4o-2024-08-06"

        self._parser = ProblemParser(client, model_to_use=self._parsing_model)
        self.assignment: Assignment = self._parser.assignment_from_pdf(assignment_pdf_path)

        self._grader = Grader(
            client,
            assignment=self.assignment.model_dump(),
            rubric=rubric,
            tests=tests or {},
            model_to_use=self._gradinng_model,
        )
        self._reporter = Reporter(client, model_to_use=self._reporting_model)

    def grade_file(
        self,
        submission_path: str,
        *,
        student_name: str,
        reports_dir: str,
    ) -> str:
        """Grade a single *.py* submission and return the PDF path."""

        graded: GradedAssignment = self._grader.grade(submission_path)

        pdf_path = os.path.join(reports_dir, f"{os.path.basename(submission_path)}_GRADED.pdf")

        self._reporter.build_pdf(graded, pdf_path, student_name=student_name)
        return pdf_path
