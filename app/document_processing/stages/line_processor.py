import re
from typing import Any

from app.document_processing.dto.processing_stage_result import ProcessingStageResult
from app.document_processing.stages.base import ProcessingStage

_MANY_BLANK_LINES = re.compile(r"\n{3,}")

class LineProcessor(ProcessingStage):
    def process(self, text: str, context: dict[str, Any] | None = None) -> ProcessingStageResult:
        normalized = _MANY_BLANK_LINES.sub("\n\n", text).strip()
        return ProcessingStageResult(text=normalized)
