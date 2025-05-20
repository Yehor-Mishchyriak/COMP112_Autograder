from typing import List, Optional

from openai import OpenAI
from pdfminer.high_level import extract_text
from pydantic import BaseModel

###############################################################################
# Pydantic models
###############################################################################

class Problem(BaseModel):
    worth: int
    description: str
    examples: Optional[str] = None


class Assignment(BaseModel):
    instructions: Optional[str] = None
    problems: List[Problem]


###############################################################################
# Parser
###############################################################################

_DEFAULT_MODEL = "o4-mini-2025-04-16"


class ProblemParser:
    """Extract *Assignment* structure from a PDF (or raw text)."""

    def __init__(self, client: OpenAI, *, model_to_use: str | None = None) -> None:
        self._client = client
        self._model = model_to_use or _DEFAULT_MODEL

    # ------------------------------------------------------------------
    # INTERNAL USE
    # ------------------------------------------------------------------

    @staticmethod
    def _read_pdf(path: str) -> str:
        """Return plain text extracted from *path* using pdfminer."""
        try:
            # pdfminer expects a *file* or a path-like; Path works fine.
            return extract_text(path)
        except Exception as exc:
            raise RuntimeError(f"Failed to read/extract PDF '{path}': {exc}") from exc

    def _parse_assignment_text(self, raw_text: str) -> Assignment:
        """Ask the LLM to clean + structure *raw_text* into an Assignment."""
        system_prompt = (
            "Your task: given a homework assignment hand-out, extract a JSON "
            "object with the following keys:\n\n"
            "{\n  'instructions': <string|null>,\n  'problems': [\n    { 'worth': <int>, 'description': <string>, 'examples': <string|null> },\n    ...\n  ]\n}\n\n"
            "* Fix obvious typos in both instructions and descriptions.\n"
            "* Preserve code examples and indentation in 'examples'."
        )

        response = self._client.beta.chat.completions.parse(
            model=self._model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": raw_text},
            ],
            response_format=Assignment,
        )
        
        return response

    # ------------------------------------------------------------------
    # PUBLIC USE
    # ------------------------------------------------------------------

    def assignment_from_pdf(self, pdf_path: str) -> Assignment:
        """Read *pdf_path* → text → *Assignment* (raises on failure)."""
        raw_text = self._read_pdf(pdf_path)
        return self._parse_assignment_text(raw_text)

    def assignment_from_text(self, text: str) -> Assignment:
        """Directly parse *text* (useful for debugging without PDF)."""
        return self._parse_assignment_text(text)
