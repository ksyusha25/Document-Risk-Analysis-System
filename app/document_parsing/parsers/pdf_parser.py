from io import BytesIO

import pdfplumber

from app.document_parsing.dto.parsed_document import ParsedDocument
from app.document_parsing.parsers.base import Parser

class PdfDocumentParser(Parser):
    supported_extensions = {'.pdf'}

    def parse(self, file_name: str, content: bytes) -> ParsedDocument:
        warnings: list[str] = []
        try:
            parts: list[str] = []
            with pdfplumber.open(BytesIO(content)) as pdf:
                for i, page in enumerate(pdf.pages, start=1):
                    page_text = page.extract_text() or ''
                    if page_text:
                        parts.append(page_text)
                    else:
                        warnings.append(f"Страница {i} не содержит извлекаемого текста")
                    for raw_table in page.extract_tables():
                        table_lines: list[str] = []
                        for row in raw_table:
                            cells = [(c or '').replace('\n', ' ') for c in row]
                            if any(cells):
                                table_lines.append(' | '.join(cells))
                        if table_lines:
                            parts.append('[TABLE]')
                            parts.extend(table_lines)
                            parts.append('')
            return ParsedDocument(
                text='\n'.join(parts),
                file_name=file_name,
                file_extension='.pdf',
                warnings=warnings,
            )
        except Exception as exc:
            raise ValueError(f"Не удалось извлечь текст из PDF-файла: {exc}") from exc
