import argparse
import os
from dotenv import load_dotenv
from openai import OpenAI
from autograder import AutoGrader

# ────────────────────────────────────────────────────────────────────────────
# RUBRIC
# ────────────────────────────────────────────────────────────────────────────
RUBRIC = {
    "correctness":    0.80,
    "style":          0.15,
    "documentation":  0.05,
}

# ────────────────────────────────────────────────────────────────────────────
# TEST CASES  (problem_key → (func_name, [ (args, expected), … ]))
# ────────────────────────────────────────────────────────────────────────────
TESTS = { # <-- THIS IS FOR HW5!
    "PROBLEM 1": (
        "remove_spaces",
        [
            (("hello ",), "hello"),
            (("I said , hello !",), "Isaid,hello!"),
            ((" is anyone listening ?? ",), "isanyonelistening??"),
        ],
    ),
    "PROBLEM 2": (
        "is_palindrome",
        [
            (("a man a plan a canal panama ",), True),
            (("moon ",), False),
            ((" nurses run ",), True),
            ((" tacocat ",), True),
            ((" spatula dog ",), False),
            ((" never odd or even ",), True),
            (("k ",), True),
        ],
    ),
    "PROBLEM 3": (
        "finder",
        [
            (("dog ",   "dog eat dog world "), 8),
            (("green ", "orange red black "),  -1),
            (("ea ",    "heat the tea leaning back "), 10),
            (("he ",    "heat the tea leaning back "), 6),
            (("hea",    "heat the tea leaning back "), 0),
        ],
    ),
    "PROBLEM 4": (
        "pyramid",
        [ ((5,), None), ((15,), None), ((25,), None) ],
    ),
}

DEFAULT_MODEL = "o4-mini-2025-04-16"

# ────────────────────────────────────────────────────────────────────────────
# CLI
# ────────────────────────────────────────────────────────────────────────────
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Grade a single HW05 submission")
    p.add_argument("--pdf",        required=True, help="Path to the assignment")
    p.add_argument("--submission", required=True, help="Path to student's submission")
    p.add_argument("--student",    required=True, help="Student's name")
    p.add_argument("--reports",    default="../reports", help="Output directory for PDF reports")
    return p.parse_args()

def main() -> None:
    
    args = parse_args()
    
    load_dotenv()
    api_key = os.getenv("API_KEY")
    client = OpenAI(api_key=api_key)

    auto = AutoGrader(
        client,
        assignment_pdf_path=args.pdf,
        rubric=RUBRIC,
        tests=TESTS,
        parsing_model   = DEFAULT_MODEL,
        gradinng_model  = DEFAULT_MODEL,
        reporting_model = "gpt-4o-2024-08-06",
    )

    student_name = args.student
    pdf_report = auto.grade_file(
        submission_path=args.submission,
        student_name=student_name,
        reports_dir=args.reports,
    )
    print(f"PDF report generated → {pdf_report}")

if __name__ == "__main__":
    main()
