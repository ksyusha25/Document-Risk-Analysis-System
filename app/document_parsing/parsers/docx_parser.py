from io import BytesIO
from typing import Any

import docx
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

from app.document_parsing.dto.parsed_document import ParsedDocument
from app.document_parsing.parsers.base import Parser

_W_P = qn('w:p')
_W_TBL = qn('w:tbl')

def _docx_hdrftr_lines(hdrftr: Any) -> list[str]:
    if hdrftr.is_linked_to_previous:
        return []
    lines = [p.text for p in hdrftr.paragraphs if p.text.strip()]
    for table in hdrftr.tables:
        for row in table.rows:
            cell_texts = [cell.text for cell in row.cells]
            lines.append(' | '.join(cell_texts))
    return lines

class DocxDocumentParser(Parser):
    supported_extensions = {'.docx'}

    def parse(self, file_name: str, content: bytes) -> ParsedDocument:
        try:
            document = docx.Document(BytesIO(content))
            lines: list[str] = []

            for section in document.sections:
                header_lines = _docx_hdrftr_lines(section.header)
                if header_lines:
                    lines.append('[HEADER]')
                    lines.extend(header_lines)

            for child in document.element.body:
                if child.tag == _W_P:
                    lines.append(Paragraph(child, document).text)
                elif child.tag == _W_TBL:
                    for row in Table(child, document).rows:
                        cell_texts = [cell.text for cell in row.cells]
                        lines.append(' | '.join(cell_texts))

            for section in document.sections:
                footer_lines = _docx_hdrftr_lines(section.footer)
                if footer_lines:
                    lines.append('[FOOTER]')
                    lines.extend(footer_lines)

            return ParsedDocument(
                text='\n'.join(lines),
                file_name=file_name,
                file_extension='.docx',
            )
        except Exception as exc:
            raise ValueError(f"Не удалось извлечь текст из DOCX-файла: {exc}") from exc
