from app.document_parsing.dto import ParsedDocument
from app.document_processing.dto.processed_document import ProcessedDocument
from app.document_processing.pipeline.processing_pipeline import ProcessingPipeline
from app.document_processing.stages.line_processor import LineProcessor
from app.document_processing.stages.pdf_artifact_cleaner import PdfArtifactCleaner
from app.document_processing.stages.text_normalizer import TextNormalizer

class DocumentProcessingService:
    def process(self, parsed_document: ParsedDocument) -> ProcessedDocument:
        raw_text = parsed_document.text
        if not raw_text or not raw_text.strip():
            raise ValueError("Текст документа не должен быть пустым.")

        stages = [TextNormalizer(), LineProcessor()]
        if parsed_document.file_extension.lower() == '.pdf':
            stages.insert(1, PdfArtifactCleaner())

        pipeline = ProcessingPipeline(stages)
        pipeline_result = pipeline.process(raw_text, context=parsed_document.metadata)

        normalized_text = pipeline_result.text.strip()
        if not normalized_text:
            raise ValueError("После обработки текст документа оказался пустым.")

        lines = [line for line in normalized_text.splitlines() if line.strip()]
        compact_text = self._build_compact_text(normalized_text)

        warnings = list(parsed_document.warnings)
        warnings.extend(pipeline_result.warnings)
        warnings.extend(self._collect_warnings(lines))

        return ProcessedDocument(
            normalized_text=normalized_text,
            compact_text=compact_text,
            lines=lines,
            warnings=warnings,
        )

    @staticmethod
    def _build_compact_text(normalized_text: str) -> str:
        paragraphs: list[str] = []
        current: list[str] = []
        for line in normalized_text.splitlines():
            if line.strip():
                current.append(line)
            else:
                if current:
                    paragraphs.append(" ".join(current))
                    current = []
        if current:
            paragraphs.append(" ".join(current))
        return "\n".join(paragraphs)

    @staticmethod
    def _collect_warnings(non_empty_lines: list[str]) -> list[str]:
        warnings: list[str] = []
        if non_empty_lines:
            short_count = sum(1 for line in non_empty_lines if len(line) < 10)
            if short_count / len(non_empty_lines) > 0.5:
                warnings.append(
                    "Документ содержит много коротких строк — "
                    "возможны артефакты извлечения текста"
                )
        return warnings
