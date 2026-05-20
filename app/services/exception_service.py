from sqlalchemy.orm import Session

from app.exception_management.dto import ExceptionCheckRequest
from app.models.exception import ExceptionRule
from app.repositories.exception_repository import ExceptionRepository
from app.schemas.exception import ExceptionCreate, ExceptionMatchContext, ExceptionMatchResult, ExceptionUpdate

class ExceptionService:
    def __init__(
        self,
        exception_repository: ExceptionRepository | None = None,
        db: Session | None = None,
    ) -> None:
        self.exception_repository = exception_repository or ExceptionRepository()
        self._db = db

    def get_exception(self, db: Session, exception_id: int) -> ExceptionRule | None:
        return self.exception_repository.get_by_id(db, exception_id)

    def list_exceptions(
        self,
        db: Session,
        offset: int = 0,
        limit: int = 100,
    ) -> tuple[list[ExceptionRule], int]:
        items = self.exception_repository.list(db, offset=offset, limit=limit)
        total = self.exception_repository.count(db)
        return items, total

    def create_exception(
        self,
        db: Session,
        data: ExceptionCreate,
        user_id: int,
    ) -> ExceptionRule:
        exception_item = ExceptionRule(
            user_id=user_id,
            type_id=data.type_id,
            channel_id=data.channel_id,
            value=data.value,
            is_blocking=data.is_blocking,
            description=data.description,
            is_active=True,
            expires_at=data.expires_at,
        )
        return self.exception_repository.create(db, exception_item)

    def update_exception(
        self,
        db: Session,
        exception_item: ExceptionRule,
        data: ExceptionUpdate,
    ) -> ExceptionRule:
        if "type_id" in data.model_fields_set:
            exception_item.type_id = data.type_id
        if "channel_id" in data.model_fields_set:
            exception_item.channel_id = data.channel_id
        if "value" in data.model_fields_set:
            exception_item.value = data.value
        if "is_blocking" in data.model_fields_set:
            exception_item.is_blocking = data.is_blocking
        if "description" in data.model_fields_set:
            exception_item.description = data.description
        if "is_active" in data.model_fields_set:
            exception_item.is_active = data.is_active
        if "expires_at" in data.model_fields_set:
            exception_item.expires_at = data.expires_at
        return self.exception_repository.update(db, exception_item)

    def find_matching_exception(
        self,
        request: ExceptionCheckRequest,
    ) -> ExceptionRule | None:
        if self._db is None:
            raise ValueError("ExceptionService requires db session in constructor for find_matching_exception")
        candidates = self.exception_repository.find_active_candidates(
            self._db,
            channel_id=request.channel_id,
        )
        for candidate in candidates:
            target_value: str | None = None
            type_name = (candidate.type.name or "").upper()

            if type_name == "SENDER_EMAIL":
                target_value = request.sender
            elif type_name == "RECIPIENT_EMAIL":
                target_value = request.recipient
            elif type_name == "DOCUMENT_HASH":
                target_value = request.file_hash
            elif type_name == "CHANNEL_ID":
                target_value = str(request.channel_id) if request.channel_id is not None else None

            if target_value is not None and candidate.value == target_value:
                return candidate

        return None

    def deactivate_exception(self, db: Session, exception_item: ExceptionRule) -> ExceptionRule:
        exception_item.is_active = False
        return self.exception_repository.update(db, exception_item)

    def delete_exception(self, db: Session, exception_item: ExceptionRule) -> None:
        self.exception_repository.delete(db, exception_item)
