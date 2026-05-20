from app.document_parsing.dto.parsed_document import ParsedDocument
from app.document_parsing.parsers.base import Parser

class TxtDocumentParser(Parser):
    supported_extensions = {'.txt'}

    def parse(self, file_name: str, content: bytes) -> ParsedDocument:
        try:
            text = content.decode('utf-8')
        except UnicodeDecodeError as exc:
            raise ValueError("Не удалось декодировать TXT-файл как UTF-8.") from exc
        return ParsedDocument(text=text, file_name=file_name, file_extension='.txt')
