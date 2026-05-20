from abc import ABC, abstractmethod

from app.document_parsing.dto.parsed_document import ParsedDocument

class Parser(ABC):
    supported_extensions: set[str]

    @abstractmethod
    def parse(self, file_name: str, content: bytes) -> ParsedDocument:
        raise NotImplementedError
