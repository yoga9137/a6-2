"""DB 접근만 맡는다. 무엇이 옳은 값인지는 판단하지 않는다."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.memo import Memo


class MemoRepository:
    def __init__(self, session: Session):
        self.session = session

    def find_all(self, keyword: str = "") -> list[Memo]:
        query = select(Memo).order_by(Memo.id.desc())
        if keyword:
            # autoescape: 검색어의 %와 _를 와일드카드가 아닌 글자로 다룬다
            query = query.where(Memo.title.contains(keyword, autoescape=True))
        return list(self.session.scalars(query))

    def find(self, memo_id: int) -> Memo | None:
        return self.session.get(Memo, memo_id)

    def save(self, memo: Memo) -> Memo:
        self.session.add(memo)
        self.session.commit()
        return memo

    def delete(self, memo: Memo) -> None:
        self.session.delete(memo)
        self.session.commit()
