from sqlalchemy.orm import Session
from typing import List, Optional
from .. import models

# 카드 조회 (ID 기준)
def get_card(db: Session, card_id: int) -> Optional[models.Card]:
    return db.query(models.Card).filter(models.Card.id == card_id).first()

# 카드 조회 (HS ID 기준)
def get_card_by_hs_id(db: Session, hs_id: str) -> Optional[models.Card]:
    return db.query(models.Card).filter(models.Card.hs_id == hs_id).first()

# 여러 카드 조회 (HS ID 리스트 기준)
def get_cards_by_hs_ids(db: Session, hs_ids: List[str]) -> List[models.Card]:
    return db.query(models.Card).filter(models.Card.hs_id.in_(hs_ids)).all()

# 카드 목록 조회 (Paginatgion)
def get_cards(db: Session, skip: int = 0, limit: int = 100) -> List[models.Card]:
    return db.query(models.Card).offset(skip).limit(limit).all()
