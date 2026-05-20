ROLES: list[dict[str, str]] = [
    {"name": "ADMIN", "description": "администратор системы"},
    {"name": "SUPER_ADMIN", "description": "супер-администратор системы"},
]

ANALYZE_STATUSES: list[dict[str, str]] = [
    {"name": "RECEIVED", "description": "документ получен системой"},
    {"name": "PARSED", "description": "текст извлечен из документа"},
    {"name": "PROCESSED", "description": "текст подготовлен к анализу"},
    {"name": "ANALYSED", "description": "анализ документа выполнен"},
    {"name": "COMPLETED", "description": "проверка завершена успешно"},
    {"name": "FAILED", "description": "проверка завершена с ошибкой"},
]

ANALYZE_RESULTS: list[dict[str, str]] = [
    {"name": "ALLOWED", "description": "передача документа разрешена"},
    {"name": "BLOCKED", "description": "передача документа заблокирована"},
]

EXCEPTION_TYPES: list[dict[str, str]] = [
    {"name": "SENDER_EMAIL", "description": "адрес отправителя"},
    {"name": "RECIPIENT_EMAIL", "description": "адрес получателя"},
    {"name": "DOCUMENT_HASH", "description": "хэш документа"},
]

CHANNELS: list[dict[str, str]] = [
    {"name": "EMAIL", "description": "электронная почта"},
    {"name": "MESSENGER", "description": "корпоративный мессенджер"},
    {"name": "FILE_STORAGE", "description": "файловое хранилище"},
    {"name": "OTHER", "description": "иной канал передачи"},
]
