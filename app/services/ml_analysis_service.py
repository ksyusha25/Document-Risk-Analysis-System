import json
import re
import time

from app.core.config import settings
from app.schemas.document_analysis import ProcessedDocument
from app.schemas.ml_analysis import MLAnalysisDiagnostics, MLAnalysisResult, SensitiveFragment
from app.services.ml_analysis_client import OllamaClient

_PROMPT_TEMPLATE = """\
Ты — система выявления семантически чувствительной информации в корпоративных документах.
Твоя задача — найти информацию, которую невозможно надёжно описать регулярными выражениями.

Возвращай ТОЛЬКО следующие виды информации, если они явно присутствуют в тексте:
- внутренние сведения компании: внутренние проекты, организационные решения, кадровые назначения
- коммерческие условия: индивидуальные скидки, ценовая политика, структура затрат
- прогнозы прибыли и финансовые показатели, изложенные в свободной форме
- клиентские или договорные сведения, описанные неформально (без использования формализованных идентификаторов)
- кадровые сведения: условия найма, компенсации, характеристики сотрудников

НИКОГДА не возвращай:
- адреса электронной почты
- номера телефонов
- серии и номера паспортов
- номера СНИЛС
- ИНН физических лиц и организаций
- номера банковских карт
- БИК банков
- номера банковских счетов и расчётных счетов
- пустые поля форм и анкет (например, "Фамилия: ____", "Паспортные данные: ___", "Дата: __.__.__")
- шаблоны документов, анкеты и бланки без заполненных значений

Верни ответ строго в формате JSON без markdown-обёрток и пояснений.
Поле text должно содержать точную подстроку из переданного текста.

Формат ответа:
{{
  "sensitive_data_found": true,
  "fragments": [
    {{
      "text": "<точная подстрока из текста>",
      "start_position": <целое число>,
      "end_position": <целое число>,
      "category": "<INTERNAL_INFO | COMMERCIAL_CONDITIONS | FINANCIAL_DATA | CLIENT_DATA | CONTRACT_DATA | HR_DATA>",
      "reason": "<краткое обоснование>"
    }}
  ]
}}

Если чувствительной информации не найдено:
{{"sensitive_data_found": false, "fragments": []}}

Текст для анализа:
{text}"""

_ALLOWED_CATEGORIES: frozenset[str] = frozenset({
    "INTERNAL_INFO",
    "COMMERCIAL_CONDITIONS",
    "FINANCIAL_DATA",
    "HR_DATA",
    "CLIENT_DATA",
    "CONTRACT_DATA",
})

_FORMALIZED_LABEL_MARKERS: tuple[str, ...] = (
    "фамилия:",
    "имя:",
    "отчество:",
    "дата рождения:",
    "паспорт:",
    "паспортные данные:",
    "снилс:",
    "инн:",
    "телефон:",
    "email:",
    "адрес регистрации:",
    "банковская карта:",
    "номер счета:",
    "бик:",
    "номер договора:",
)

_SERVICE_HEADERS: frozenset[str] = frozenset({
    "базовый текстовый блок",
    "персональные данные в обычном тексте",
    "финансовая информация",
    "корпоративная чувствительная информация для ml-анализа",
    "нечувствительный текст",
    "поля с пустыми значениями",
    "данные с нестандартным форматированием",
    "специальные символы и смешанные данные",
    "кириллица и латиница",
    "таблица сотрудников",
    "анкетная форма",
    "фото",
})

_FORMALIZED_PATTERNS: list[re.Pattern] = [
    re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}"),
    re.compile(r"(?:\+7|8)[\s(]?\d{3}[\s)\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}"),
    re.compile(r"\b\d{4}\s+\d{6}\b"),
    re.compile(r"\b\d{3}-\d{3}-\d{3}[\s\-]?\d{2}\b"),
    re.compile(r"\bИНН\s*:?\s*\d{10,12}", re.IGNORECASE),
    re.compile(r"\b\d{4}[\s\-]\d{4}[\s\-]\d{4}[\s\-]\d{4}\b"),
    re.compile(r"\bБИК\s*:?\s*\d{9}", re.IGNORECASE),
    re.compile(r"\b\d{20}\b"),
    re.compile(r"Номер\s+договора", re.IGNORECASE),
    re.compile(r"Номер\s+счет", re.IGNORECASE),
    re.compile(r"Банковская\s+карта", re.IGNORECASE),
]

_FULLNAME_RE: re.Pattern = re.compile(
    r"^[А-ЯЁ][а-яё]+ [А-ЯЁ][а-яё]+ [А-ЯЁ][а-яё]+$"
)

_SPLIT_PATTERN: re.Pattern = re.compile(
    r"\s*,\s*|\s+и\s+|\s+а\s+также\s+|\s+или\s+|\s+а\s+|\s+но\s+",
    re.IGNORECASE,
)

_MIN_PART_LENGTH: int = 20
_MIN_FRAGMENT_LENGTH: int = 20
_MAX_MERGE_GAP: int = 30

_INTERNAL_ID_RE: re.Pattern = re.compile(r"[A-Z]{2,}-[A-Z0-9]{2,}")

_PERCENT_ONLY_RE: re.Pattern = re.compile(r"^[\d\s,.\-–—]+%$")

_HR_DATA_CONTEXT_KEYWORDS: frozenset[str] = frozenset({
    "внутренний",
    "сотрудник",
    "подразделение",
    "отдел",
    "должность",
    "персонал",
    "кадров",
})

def _is_formalized(text: str) -> bool:
    return any(p.search(text) for p in _FORMALIZED_PATTERNS)

def _is_fullname(text: str) -> bool:
    return bool(_FULLNAME_RE.match(text.strip()))

def _is_sparse_hr_data(text: str, category: str | None) -> bool:
    if category != "HR_DATA":
        return False
    words = text.strip().split()
    if len(words) > 5:
        return False
    lower = text.lower()
    return not any(kw in lower for kw in _HR_DATA_CONTEXT_KEYWORDS)

def _has_formalized_label(text: str) -> bool:
    lower = text.lower()
    return any(marker in lower for marker in _FORMALIZED_LABEL_MARKERS)

def _is_service_header(text: str) -> bool:
    stripped = text.strip()
    if stripped.startswith("[CASE-") or "CASE-" in stripped:
        return True
    return stripped.lower() in _SERVICE_HEADERS

def _passes_semantic_filters(text: str, category: str | None) -> bool:
    return (
        not _is_service_header(text)
        and not _has_formalized_label(text)
        and not _is_formalized(text)
        and not _is_fullname(text)
        and not _is_sparse_hr_data(text, category)
    )

def _split_into_parts(text: str) -> list[str]:
    parts = _SPLIT_PATTERN.split(text)
    return [p.strip() for p in parts if len(p.strip()) > _MIN_PART_LENGTH]

def _is_too_short(text: str, category: str | None) -> bool:
    if len(text.strip()) >= _MIN_FRAGMENT_LENGTH:
        return False
    if category == "INTERNAL_INFO" and _INTERNAL_ID_RE.search(text.strip()):
        return False
    return True

def _is_percent_only(text: str, category: str | None) -> bool:
    if category != "FINANCIAL_DATA":
        return False
    return bool(_PERCENT_ONLY_RE.match(text.strip()))

def _expand_to_context(start: int, end: int, compact_text: str) -> tuple[int, int] | None:
    ctx_start = 0
    for i in range(start - 1, max(-1, start - 300), -1):
        if compact_text[i] in ".!?\n":
            ctx_start = i + 1
            break

    ctx_end = len(compact_text)
    for i in range(end, min(len(compact_text), end + 300)):
        if compact_text[i] in ".!?\n":
            ctx_end = i + 1
            break

    expanded = compact_text[ctx_start:ctx_end].strip()
    if len(expanded) < _MIN_FRAGMENT_LENGTH:
        return None
    actual_start = compact_text.find(expanded, ctx_start)
    if actual_start == -1:
        return None
    return actual_start, actual_start + len(expanded)

def _merge_adjacent_positions(positions: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not positions:
        return []
    sorted_pos = sorted(positions)
    merged: list[tuple[int, int]] = [sorted_pos[0]]
    for start, end in sorted_pos[1:]:
        prev_start, prev_end = merged[-1]
        if start - prev_end <= _MAX_MERGE_GAP:
            merged[-1] = (prev_start, end)
        else:
            merged.append((start, end))
    return merged

def _make_fragment(
    start: int,
    end: int,
    compact_text: str,
    category: str | None,
    reason: str | None,
) -> SensitiveFragment | None:
    actual_text = compact_text[start:end]

    if not _passes_semantic_filters(actual_text, category):
        return None

    if _is_percent_only(actual_text, category):
        expanded = _expand_to_context(start, end, compact_text)
        if expanded is None:
            return None
        start, end = expanded
        actual_text = compact_text[start:end]
        if not _passes_semantic_filters(actual_text, category):
            return None

    if _is_too_short(actual_text, category):
        return None

    return SensitiveFragment(
        text=actual_text,
        category=category,
        source="ml",
        start_position=start,
        end_position=end,
        reason=reason,
    )

def _deduplicate(fragments: list[SensitiveFragment]) -> list[SensitiveFragment]:
    seen_texts: set[str] = set()
    unique: list[SensitiveFragment] = []
    for f in fragments:
        key = re.sub(r"\s+", " ", f.text).strip().lower()
        if key not in seen_texts:
            seen_texts.add(key)
            unique.append(f)

    seen_positions: set[tuple[int, int]] = set()
    deduped: list[SensitiveFragment] = []
    for f in unique:
        pos_key = (f.start_position, f.end_position)
        if pos_key not in seen_positions:
            seen_positions.add(pos_key)
            deduped.append(f)

    result: list[SensitiveFragment] = []
    for i, f in enumerate(deduped):
        absorbed = any(
            j != i
            and f.category == other.category
            and other.start_position <= f.start_position
            and other.end_position >= f.end_position
            and (other.start_position, other.end_position) != (f.start_position, f.end_position)
            for j, other in enumerate(deduped)
        )
        if not absorbed:
            result.append(f)
    return result

def _extract_json(raw: str) -> str:
    stripped = raw.strip()
    match = re.search(r"```(?:json)?\s*([\s\S]+?)\s*```", stripped)
    if match:
        return match.group(1)
    return stripped

def _normalize_and_map(text: str) -> tuple[str, list[int]]:
    chars: list[str] = []
    pos_map: list[int] = []
    i = 0
    in_space = False
    while i < len(text):
        if text[i].isspace():
            if not in_space:
                chars.append(" ")
                pos_map.append(i)
                in_space = True
            i += 1
        else:
            chars.append(text[i])
            pos_map.append(i)
            in_space = False
            i += 1
    return "".join(chars), pos_map

def _find_in_normalized(
    norm_fragment: str,
    norm_compact: str,
    pos_map: list[int],
    compact_text: str,
    *,
    case_insensitive: bool = False,
) -> tuple[int, int] | None:
    haystack = norm_compact.lower() if case_insensitive else norm_compact
    needle = norm_fragment.lower() if case_insensitive else norm_fragment
    norm_pos = haystack.find(needle)
    if norm_pos == -1:
        return None
    orig_start = pos_map[norm_pos]
    norm_end_idx = norm_pos + len(norm_fragment)
    orig_end = pos_map[norm_end_idx] if norm_end_idx < len(pos_map) else len(compact_text)
    return orig_start, orig_end

def _resolve_position(
    fragment_text: str,
    compact_text: str,
    norm_compact: str,
    pos_map: list[int],
) -> tuple[int, int] | None:
    pos = compact_text.find(fragment_text)
    if pos != -1:
        return pos, pos + len(fragment_text)

    norm_fragment = re.sub(r"\s+", " ", fragment_text).strip()
    if not norm_fragment:
        return None

    return _find_in_normalized(
        norm_fragment, norm_compact, pos_map, compact_text, case_insensitive=True
    )

class MLAnalysisService:

    def __init__(self) -> None:
        self._client = OllamaClient(
            base_url=settings.ML_MODEL_BASE_URL,
            model_name=settings.ML_MODEL_NAME,
        )
        self._model_name = settings.ML_MODEL_NAME

    def analyze(self, processed_document: ProcessedDocument) -> MLAnalysisResult:
        text = processed_document.compact_text

        if not text.strip():
            return MLAnalysisResult(
                sensitive_data_found=False,
                fragments=[],
                diagnostics=MLAnalysisDiagnostics(
                    model=self._model_name,
                    inference_status="skipped",
                ),
            )

        prompt = _PROMPT_TEMPLATE.format(text=text)

        t0 = time.perf_counter()
        try:
            response = self._client.chat(prompt)
        except ConnectionError as exc:
            request_ms = int((time.perf_counter() - t0) * 1000)
            return MLAnalysisResult(
                sensitive_data_found=False,
                fragments=[],
                diagnostics=MLAnalysisDiagnostics(
                    model=self._model_name,
                    inference_status="failed",
                    error_message=str(exc),
                    request_duration_ms=request_ms,
                ),
            )

        request_ms = int((time.perf_counter() - t0) * 1000)
        raw_content: str = response.get("message", {}).get("content", "")
        diagnostics = MLAnalysisDiagnostics(
            model=self._model_name,
            inference_status="success",
            raw_response=raw_content,
            prompt_eval_count=response.get("prompt_eval_count"),
            eval_count=response.get("eval_count"),
            total_duration_ms=(
                response["total_duration"] // 1_000_000
                if response.get("total_duration") is not None
                else None
            ),
            request_duration_ms=request_ms,
        )

        try:
            parsed = json.loads(_extract_json(raw_content))
        except (json.JSONDecodeError, ValueError) as exc:
            diagnostics.inference_status = "failed"
            diagnostics.error_message = f"Невалидный JSON в ответе модели: {exc}"
            return MLAnalysisResult(
                sensitive_data_found=False,
                fragments=[],
                diagnostics=diagnostics,
            )

        try:
            raw_fragments = parsed.get("fragments", [])
            fragments = self._resolve_fragments(raw_fragments, text)
        except (KeyError, TypeError, ValueError) as exc:
            diagnostics.inference_status = "failed"
            diagnostics.error_message = f"Ошибка разбора фрагментов из ответа модели: {exc}"
            return MLAnalysisResult(
                sensitive_data_found=False,
                fragments=[],
                diagnostics=diagnostics,
            )

        return MLAnalysisResult(
            sensitive_data_found=len(fragments) > 0,
            fragments=fragments,
            diagnostics=diagnostics,
        )

    def _resolve_fragments(
        self, raw_fragments: list, compact_text: str
    ) -> list[SensitiveFragment]:
        norm_compact, pos_map = _normalize_and_map(compact_text)
        candidates: list[SensitiveFragment] = []

        for f in raw_fragments:
            fragment_text: str = f["text"]
            category: str | None = f.get("category")
            reason: str | None = f.get("reason")

            if category not in _ALLOWED_CATEGORIES:
                continue
            if not _passes_semantic_filters(fragment_text, category):
                continue

            resolved = _resolve_position(fragment_text, compact_text, norm_compact, pos_map)

            if resolved is not None:
                frag = _make_fragment(resolved[0], resolved[1], compact_text, category, reason)
                if frag is not None:
                    candidates.append(frag)
            else:

                part_positions: list[tuple[int, int]] = []
                for part in _split_into_parts(fragment_text):
                    if not _passes_semantic_filters(part, category):
                        continue
                    part_resolved = _resolve_position(part, compact_text, norm_compact, pos_map)
                    if part_resolved is not None:
                        part_positions.append(part_resolved)

                for seg_start, seg_end in _merge_adjacent_positions(part_positions):
                    frag = _make_fragment(seg_start, seg_end, compact_text, category, reason)
                    if frag is not None:
                        candidates.append(frag)

        return _deduplicate(candidates)
