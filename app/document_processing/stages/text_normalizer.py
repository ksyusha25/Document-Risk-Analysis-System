import re
from typing import Any

from app.document_processing.dto.processing_stage_result import ProcessingStageResult
from app.document_processing.stages.base import ProcessingStage

_UNICODE_SPACES = re.compile("[\xa0  -   　]")
_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\x80-\x9f]")
_MULTI_SPACE = re.compile(r"[ \t]+")

class TextNormalizer(ProcessingStage):
    def process(self, text: str, context: dict[str, Any] | None = None) -> ProcessingStageResult:
        normalized = text.replace("\r\n", "\n").replace("\r", "\n")
        normalized = _UNICODE_SPACES.sub(" ", normalized)
        normalized = _CONTROL_CHARS.sub("", normalized)
        normalized = "\n".join(_MULTI_SPACE.sub(" ", line).strip() for line in normalized.split("\n"))
        return ProcessingStageResult(text=normalized)
