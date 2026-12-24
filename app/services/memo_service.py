"""업무 규칙. HTTP도 SQL도 알지 못한다."""
from app.models.memo import Memo
from app.repositories.memo_repository import MemoRepository
from app.schemas.memo import MemoInput, MemoView


class MemoNotFound(Exception):
    """요청한 메모가 없다."""


class MemoService:
    def __init__(self, repository: MemoRepository):
        self.repository = repository

    def _require(self, memo_id: int) -> Memo:
        memo = self.repository.find(memo_id)
        if memo is None:
            raise MemoNotFound
        return memo

    def list(self, keyword: str = "") -> list[MemoView]:
        return [MemoView.model_validate(memo) for memo in self.repository.find_all(keyword.strip())]

    def get(self, memo_id: int) -> MemoView:
        return MemoView.model_validate(self._require(memo_id))

    def create(self, data: MemoInput) -> int:
        return self.repository.save(Memo(title=data.title, content=data.content)).id

    def update(self, memo_id: int, data: MemoInput) -> None:
        memo = self._require(memo_id)
        memo.title = data.title
        memo.content = data.content
        self.repository.save(memo)

    def delete(self, memo_id: int) -> None:
        self.repository.delete(self._require(memo_id))
