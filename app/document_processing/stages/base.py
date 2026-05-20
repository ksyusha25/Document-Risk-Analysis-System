from abc import ABC, abstractmethod
from typing import Any

from app.document_processing.dto.processing_stage_result import ProcessingStageResult

class ProcessingStage(ABC):
    @abstractmethod
    def process(self, text: str, context: dict[str, Any] | None = None) -> ProcessingStageResult:
        raise NotImplementedError
