import pytest

from app.schemas.document_analysis import ProcessedDocument
from app.services.document_processing_service import DocumentProcessingService

_SHORT_LINES_WARNING = (
    "Документ содержит много коротких строк — "
    "возможны артефакты извлечения текста"
)

@pytest.fixture
def svc() -> DocumentProcessingService:
    return DocumentProcessingService()

class TestEmptyInput:
    @pytest.mark.parametrize("raw_text", ["", "   ", "\n\n\t"])
    def test_raises_value_error(self, svc: DocumentProcessingService, raw_text: str) -> None:
        with pytest.raises(ValueError):
            svc.process(raw_text)

    def test_only_control_chars_raises(self, svc: DocumentProcessingService) -> None:

        with pytest.raises(ValueError):
            svc.process("\x00\x01\x02")

class TestLineBreakNormalization:
    def test_crlf_converted_to_lf(self, svc: DocumentProcessingService) -> None:
        result = svc.process("line1\r\nline2\r\nline3")
        assert "\r" not in result.normalized_text
        assert result.normalized_text == "line1\nline2\nline3"

    def test_cr_converted_to_lf(self, svc: DocumentProcessingService) -> None:
        result = svc.process("line1\rline2\rline3")
        assert "\r" not in result.normalized_text
        assert result.normalized_text == "line1\nline2\nline3"

    def test_mixed_crlf_and_cr(self, svc: DocumentProcessingService) -> None:
        result = svc.process("a\r\nb\rc")
        assert "\r" not in result.normalized_text
        assert result.normalized_text == "a\nb\nc"

    def test_no_cr_survives_in_any_field(self, svc: DocumentProcessingService) -> None:
        result = svc.process("x\r\ny\rz")
        assert "\r" not in result.normalized_text
        assert "\r" not in result.compact_text
        assert all("\r" not in line for line in result.lines)

class TestWhitespaceNormalization:
    def test_multiple_spaces_collapsed(self, svc: DocumentProcessingService) -> None:
        result = svc.process("hello   world")
        assert result.normalized_text == "hello world"

    def test_tabs_collapsed_to_space(self, svc: DocumentProcessingService) -> None:
        result = svc.process("col1\t\tcol2")
        assert result.normalized_text == "col1 col2"

    def test_mixed_spaces_and_tabs_collapsed(self, svc: DocumentProcessingService) -> None:
        result = svc.process("a \t  b")
        assert result.normalized_text == "a b"

    def test_leading_trailing_spaces_stripped_from_single_line(
        self, svc: DocumentProcessingService
    ) -> None:
        result = svc.process("   leading and trailing   ")
        assert result.normalized_text == "leading and trailing"

    def test_each_line_stripped_independently(self, svc: DocumentProcessingService) -> None:
        result = svc.process("  line one  \n  line two  ")
        assert result.normalized_text == "line one\nline two"

    def test_tab_content_preserved_as_space(self, svc: DocumentProcessingService) -> None:

        result = svc.process("before\tafter")
        assert "before" in result.normalized_text
        assert "after" in result.normalized_text

class TestUnicodeSpaceReplacement:
    @pytest.mark.parametrize(
        "space_char",
        [
            "\xa0",
            " ",
            " ",
            " ",
            " ",
            "　",
        ],
    )
    def test_unicode_space_replaced_by_regular_space(
        self, svc: DocumentProcessingService, space_char: str
    ) -> None:
        result = svc.process(f"word{space_char}word")
        assert space_char not in result.normalized_text
        assert "word word" in result.normalized_text

    def test_multiple_unicode_spaces_collapsed_to_one(
        self, svc: DocumentProcessingService
    ) -> None:

        result = svc.process("a\xa0\xa0\xa0b")
        assert result.normalized_text == "a b"

    def test_nbsp_at_line_edge_stripped(self, svc: DocumentProcessingService) -> None:
        result = svc.process("\xa0text\xa0")
        assert result.normalized_text == "text"

class TestControlCharRemoval:
    @pytest.mark.parametrize(
        "ctrl_char",
        [
            "\x00",
            "\x01",
            "\x07",
            "\x08",
            "\x0b",
            "\x0c",
            "\x1f",
            "\x7f",
        ],
    )
    def test_control_char_removed(
        self, svc: DocumentProcessingService, ctrl_char: str
    ) -> None:
        result = svc.process(f"before{ctrl_char}after")
        assert ctrl_char not in result.normalized_text
        assert "beforeafter" in result.normalized_text

    def test_newline_preserved(self, svc: DocumentProcessingService) -> None:
        result = svc.process("line1\nline2")
        assert "\n" in result.normalized_text

    def test_tab_not_removed(self, svc: DocumentProcessingService) -> None:

        result = svc.process("a\tb")
        assert "a" in result.normalized_text
        assert "b" in result.normalized_text

    def test_control_chars_between_words_join_without_space(
        self, svc: DocumentProcessingService
    ) -> None:

        result = svc.process("foo\x00bar")
        assert "foobar" in result.normalized_text
        assert "foo bar" not in result.normalized_text

class TestBlankLineCollapsing:
    def test_three_blank_lines_collapsed_to_one(self, svc: DocumentProcessingService) -> None:
        result = svc.process("para1\n\n\n\npara2")
        assert "\n\n\n" not in result.normalized_text
        assert "para1" in result.normalized_text
        assert "para2" in result.normalized_text

    def test_five_blank_lines_collapsed(self, svc: DocumentProcessingService) -> None:
        result = svc.process("a\n\n\n\n\n\nb")
        assert "\n\n\n" not in result.normalized_text

    def test_single_blank_line_preserved(self, svc: DocumentProcessingService) -> None:
        result = svc.process("para1\n\npara2")
        assert result.normalized_text == "para1\n\npara2"

    def test_no_leading_or_trailing_blank_lines(self, svc: DocumentProcessingService) -> None:
        result = svc.process("\n\ntext\n\n")
        assert not result.normalized_text.startswith("\n")
        assert not result.normalized_text.endswith("\n")

class TestCompactText:
    def test_single_paragraph_lines_joined_with_space(
        self, svc: DocumentProcessingService
    ) -> None:
        result = svc.process("+7\n999\n123-45-67")
        assert result.compact_text == "+7 999 123-45-67"

    def test_two_paragraphs_separated_by_newline(self, svc: DocumentProcessingService) -> None:
        result = svc.process("Строка 1\nСтрока 2\n\nСтрока 3")
        compact_lines = result.compact_text.split("\n")
        assert len(compact_lines) == 2
        assert compact_lines[0] == "Строка 1 Строка 2"
        assert compact_lines[1] == "Строка 3"

    def test_compact_text_is_not_single_string_for_multiple_paragraphs(
        self, svc: DocumentProcessingService
    ) -> None:
        result = svc.process("Абзац 1\n\nАбзац 2")
        assert "\n" in result.compact_text

    def test_different_paragraphs_not_merged(self, svc: DocumentProcessingService) -> None:
        result = svc.process("Иванов\n\nПетров")
        assert "Иванов Петров" not in result.compact_text

    def test_multiline_phone_in_single_paragraph(
        self, svc: DocumentProcessingService
    ) -> None:
        result = svc.process("Контакт:\n+7\n999\n123-45-67\n\nКонец")
        lines = result.compact_text.split("\n")
        assert lines[0] == "Контакт: +7 999 123-45-67"
        assert lines[1] == "Конец"

    def test_compact_text_has_no_extra_blank_lines(
        self, svc: DocumentProcessingService
    ) -> None:

        result = svc.process("a\n\n\n\nb")
        assert "\n\n" not in result.compact_text

class TestLines:
    def test_lines_contains_no_empty_strings(self, svc: DocumentProcessingService) -> None:
        result = svc.process("line1\n\nline2\n\n\nline3")
        assert "" not in result.lines

    def test_lines_match_non_empty_splitlines_of_normalized_text(
        self, svc: DocumentProcessingService
    ) -> None:
        result = svc.process("  hello  \n\n  world  ")
        expected = [l for l in result.normalized_text.splitlines() if l.strip()]
        assert result.lines == expected

    def test_lines_count_matches_non_empty_paragraphs(
        self, svc: DocumentProcessingService
    ) -> None:
        result = svc.process("a\nb\n\nc\nd")
        assert result.lines == ["a", "b", "c", "d"]

    def test_lines_do_not_contain_whitespace_only_entries(
        self, svc: DocumentProcessingService
    ) -> None:
        result = svc.process("text\n   \nmore text")
        assert all(line.strip() for line in result.lines)

class TestWarnings:
    def test_warning_when_majority_of_lines_are_short(
        self, svc: DocumentProcessingService
    ) -> None:

        short_lines = ["ab", "cd", "ef", "gh", "ij"]
        long_line = "Это достаточно длинная строка"
        result = svc.process("\n".join(short_lines + [long_line]))
        assert _SHORT_LINES_WARNING in result.warnings

    def test_no_warning_for_normal_length_lines(self, svc: DocumentProcessingService) -> None:
        text = (
            "Это обычная строка с нормальной длиной.\n"
            "Ещё одна нормальная строка документа."
        )
        result = svc.process(text)
        assert result.warnings == []

    def test_no_warning_when_short_lines_are_minority(
        self, svc: DocumentProcessingService
    ) -> None:

        lines = [
            "Достаточно длинная строка",
            "Ещё одна длинная строка",
            "ab",
            "Снова длинная строка",
            "И последняя длинная",
        ]
        result = svc.process("\n".join(lines))
        assert result.warnings == []

    def test_no_warning_at_exact_50_percent_boundary(
        self, svc: DocumentProcessingService
    ) -> None:

        lines = ["ab", "cd", "Длинная строка раз", "Длинная строка два"]
        result = svc.process("\n".join(lines))
        assert result.warnings == []

    def test_warning_triggered_just_above_50_percent(
        self, svc: DocumentProcessingService
    ) -> None:

        lines = ["ab", "cd", "ef", "Длинная строка раз", "Длинная строка два"]
        result = svc.process("\n".join(lines))
        assert _SHORT_LINES_WARNING in result.warnings

    def test_warnings_do_not_block_processing(self, svc: DocumentProcessingService) -> None:

        short_text = "\n".join(["ab"] * 10)
        result = svc.process(short_text)
        assert result.normalized_text
        assert result.compact_text
        assert result.lines

class TestDomainPatternsPreserved:
    def test_email_with_spaces_not_reconstructed(self, svc: DocumentProcessingService) -> None:
        raw = "ivanov @ example . com"
        result = svc.process(raw)

        assert "ivanov@example.com" not in result.normalized_text
        assert "ivanov @ example . com" in result.normalized_text

    def test_phone_fragments_not_joined_domain_wise(
        self, svc: DocumentProcessingService
    ) -> None:
        raw = "123 - 456 - 789 00"
        result = svc.process(raw)

        assert "123 - 456 - 789 00" in result.normalized_text
        assert "123456789" not in result.normalized_text

    def test_multiple_spaces_around_domain_fragments_collapsed(
        self, svc: DocumentProcessingService
    ) -> None:

        raw = "ivanov  @  example  .  com"
        result = svc.process(raw)
        assert "ivanov @ example . com" in result.normalized_text

class TestDocumentStructure:
    def test_multi_paragraph_structure_preserved_in_normalized(
        self, svc: DocumentProcessingService
    ) -> None:
        raw = (
            "Раздел 1\n"
            "Первый абзац.\n"
            "\n"
            "Раздел 2\n"
            "- Пункт один\n"
            "- Пункт два\n"
            "\n"
            "Имя | Должность\n"
            "Иванов | Директор"
        )
        result = svc.process(raw)
        assert "Раздел 1" in result.normalized_text
        assert "Раздел 2" in result.normalized_text
        assert "Иванов | Директор" in result.normalized_text
        assert "\n\n" in result.normalized_text

    def test_compact_text_not_single_string_for_structured_doc(
        self, svc: DocumentProcessingService
    ) -> None:
        raw = "Заголовок\n\nТело документа.\n\nЗаключение."
        result = svc.process(raw)
        assert "\n" in result.compact_text
        assert result.compact_text.count("\n") >= 1

    def test_result_is_processed_document_instance(
        self, svc: DocumentProcessingService
    ) -> None:
        result = svc.process("Тестовый текст")
        assert isinstance(result, ProcessedDocument)

    def test_result_has_no_raw_text_field(self, svc: DocumentProcessingService) -> None:
        result = svc.process("Тестовый текст")
        assert not hasattr(result, "raw_text")

    def test_all_fields_have_correct_types(self, svc: DocumentProcessingService) -> None:
        result = svc.process("Строка первая\n\nСтрока вторая")
        assert isinstance(result.normalized_text, str)
        assert isinstance(result.compact_text, str)
        assert isinstance(result.lines, list)
        assert isinstance(result.warnings, list)

    def test_lines_are_subset_of_normalized_text_content(
        self, svc: DocumentProcessingService
    ) -> None:
        result = svc.process("abc\n\ndef\n\nghi")
        for line in result.lines:
            assert line in result.normalized_text
