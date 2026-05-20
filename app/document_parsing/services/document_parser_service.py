from app.document_parsing.dto.parsed_document import ParsedDocument
from app.document_parsing.parsers.docx_parser import DocxDocumentParser
from app.document_parsing.parsers.pdf_parser import PdfDocumentParser
from app.document_parsing.parsers.txt_parser import TxtDocumentParser
from app.document_parsing.registry.parser_registry import ParserRegistry

class DocumentParserService:
    def __init__(self, parser_registry: ParserRegistry | None = None) -> None:
        self._registry = parser_registry or ParserRegistry()
        if parser_registry is None:
            self._registry.register(TxtDocumentParser())
            self._registry.register(DocxDocumentParser())
            self._registry.register(PdfDocumentParser())

    def parse(self, file_name: str, content: bytes) -> ParsedDocument:
        if not file_name:
            raise ValueError("Имя файла не должно быть пустым.")
        if not content:
            raise ValueError("Содержимое файла не должно быть пустым.")

        parser = self._registry.get_parser(file_name)
        parsed = parser.parse(file_name, content)
        if not parsed.text.strip():
            raise ValueError(f"Не удалось извлечь текст из файла '{file_name}'.")
        return parsed
