from typing import Any

from app.document_processing.dto.processing_stage_result import ProcessingStageResult
from app.document_processing.stages.base import ProcessingStage

class ProcessingPipeline:
    def __init__(self, stages: list[ProcessingStage]) -> None:
        self._stages = stages

    def process(self, text: str, context: dict[str, Any] | None = None) -> ProcessingStageResult:
        current_text = text
        warnings: list[str] = []
        for stage in self._stages:
            result = stage.process(current_text, context=context)
            current_text = result.text
            warnings.extend(result.warnings)
        return ProcessingStageResult(text=current_text, warnings=warnings)
