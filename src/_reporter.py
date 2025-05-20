import json
import os
from typing import Any

from openai import OpenAI
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from _grader import GradedAssignment

###############################################################################
# Helper – generate narrative with LLM
###############################################################################

def _generate_narrative(client: OpenAI, graded: GradedAssignment, *, model: str) -> str:
    """Return a friendly markdown summary for the student."""

    prompt = (
        "You are an enthusiastic teaching assistant.  Summarise the grading "
        "results below into a concise, encouraging report.  End with two or "
        "three specific improvement suggestions.  Use bullet points or "
        "numbered lists where helpful.  Output plain markdown (no JSON).\n\n"
        + json.dumps(graded.model_dump(), indent=2)
    )

    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user",   "content": prompt},
        ],
        temperature=0.8,
    )
    return resp.choices[0].message.content.strip()

###############################################################################
# Reporter class
###############################################################################

class Reporter:
    """Turn a `GradedAssignment` (or raw JSON string) into a PDF — path args are plain strings."""

    def __init__(self, client: OpenAI, *, model_to_use: str | None = None) -> None:
        self._client = client
        self._model  = model_to_use or "gpt-4o-2024-08-06"

    # ------------------------------------------------------------------
    # internal util
    # ------------------------------------------------------------------
    @staticmethod
    def _coerce(model_like: Any) -> GradedAssignment:
        if isinstance(model_like, GradedAssignment):
            return model_like
        if isinstance(model_like, str):
            return GradedAssignment.model_validate_json(model_like)
        if isinstance(model_like, dict):
            return GradedAssignment.model_validate(model_like)
        raise TypeError(f"Cannot coerce object of type {type(model_like).__name__} to GradedAssignment")

    # ------------------------------------------------------------------
    # public entry
    # ------------------------------------------------------------------
    def build_pdf(self, graded_in: Any, out_path: str, *, student_name: str = "Student") -> str:
        graded = self._coerce(graded_in)
        narrative = _generate_narrative(self._client, graded, model=self._model)

        # Ensure output directory exists
        os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)

        styles = getSampleStyleSheet()
        doc    = SimpleDocTemplate(out_path, pagesize=LETTER, leftMargin=72, rightMargin=72)
        elems: list = []

        # Header ------------------------------------------------------
        elems.append(Paragraph(f"<b>{student_name} - Final Report</b>", styles["Title"]))
        elems.append(Spacer(1, 12))

        # Overall grade ----------------------------------------------
        elems.append(Paragraph(f"<b>Total Grade:</b> {graded.grade}/100", styles["Heading2"]))
        elems.append(Spacer(1, 6))
        elems.append(Paragraph(graded.overall_comments, styles["BodyText"]))
        elems.append(Spacer(1, 12))

        # Per‑problem breakdown --------------------------------------
        for idx, prob in enumerate(graded.graded_problems, 1):
            elems.append(Paragraph(f"Problem {idx}: {prob.earned_points} pts", styles["Heading3"]))
            elems.append(Paragraph(prob.feedback_and_grade_justification, styles["BodyText"]))
            elems.append(Spacer(1, 8))

        # LLM narrative ----------------------------------------------
        elems.append(Spacer(1, 12))
        elems.append(Paragraph("<b>Detailed Feedback & Next Steps</b>", styles["Heading2"]))
        for line in narrative.split("\n"):
            elems.append(Paragraph(line, styles["BodyText"]))
            elems.append(Spacer(1, 4))

        doc.build(elems)
        return out_path
