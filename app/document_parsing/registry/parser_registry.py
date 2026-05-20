from app.document_parsing.parsers.base import Parser

class ParserRegistry:
    def __init__(self) -> None:
        self._parsers_by_extension: dict[str, Parser] = {}

    def register(self, parser: Parser) -> None:
        for ext in parser.supported_extensions:
            self._parsers_by_extension[ext.lower()] = parser

    def get_parser(self, file_name: str) -> Parser:
        dot_index = file_name.rfind('.')
        ext = '' if dot_index == -1 else file_name[dot_index:].lower()
        parser = self._parsers_by_extension.get(ext)
        if parser is None:
            supported = ', '.join(sorted(self._parsers_by_extension))
            raise ValueError(f"Неподдерживаемый формат файла: '{ext}'. Поддерживаются: {supported}.")
        return parser
