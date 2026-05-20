from app.document_parsing.parsers.base import Parser
from app.document_parsing.parsers.docx_parser import DocxDocumentParser
from app.document_parsing.parsers.pdf_parser import PdfDocumentParser
from app.document_parsing.parsers.txt_parser import TxtDocumentParser

__all__ = ["Parser", "TxtDocumentParser", "DocxDocumentParser", "PdfDocumentParser"]
