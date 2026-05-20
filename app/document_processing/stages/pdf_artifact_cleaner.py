import re
from typing import Any

from app.document_processing.dto.processing_stage_result import ProcessingStageResult
from app.document_processing.stages.base import ProcessingStage

_HYPHEN_BREAK = re.compile(r"(\w)-\n(\w)")
_PAGE_NUMBER_LINE = re.compile(r"^\s*\d+\s*$", re.MULTILINE)

class PdfArtifactCleaner(ProcessingStage):
    def process(self, text: str, context: dict[str, Any] | None = None) -> ProcessingStageResult:
        cleaned = _HYPHEN_BREAK.sub(r"\1\2", text)
        cleaned = _PAGE_NUMBER_LINE.sub("", cleaned)

        return ProcessingStageResult(text=cleaned)
