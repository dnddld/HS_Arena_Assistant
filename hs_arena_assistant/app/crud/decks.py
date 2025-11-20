from sqlalchemy.orm import Session
from typing import List, Optional
from .. import models, schemas

# 덱 조회
def get_deck(db: Session, deck_id: int) -> Optional[models.Deck]:
    return db.query(models.Deck).filter(models.Deck.id == deck_id).first()

# 덱 목록 조회
def get_decks(db: Session, skip: int = 0, limit: int = 100) -> List[models.Deck]:
    return db.query(models.Deck).offset(skip).limit(limit).all()

# 덱 생성
def create_deck(db: Session, deck: schemas.DeckCreate) -> models.Deck:
    db_deck = models.Deck(name=deck.name, hero_class=deck.hero_class)
    db.add(db_deck)
    db.commit()
    db.refresh(db_deck)
    return db_deck

# 덱에 카드 추가
def add_card_to_deck(db: Session, deck_id: int, card_id: int, count: int = 1) -> models.DeckCard:
    # 이미 덱에 해당 카드가 있는지 확인
    existing_item = db.query(models.DeckCard).filter(
        models.DeckCard.deck_id == deck_id,
        models.DeckCard.card_id == card_id
    ).first()
    
    if existing_item:
        existing_item.count += count
        db.commit()
        db.refresh(existing_item)
        return existing_item
    else:
        new_item = models.DeckCard(deck_id=deck_id, card_id=card_id, count=count)
        db.add(new_item)
        db.commit()
        db.refresh(new_item)
        return new_item

# 덱에서 카드 제거 (수량 감소)
def remove_card_from_deck(db: Session, deck_id: int, card_id: int, count: int = 1) -> Optional[models.DeckCard]:
    existing_item = db.query(models.DeckCard).filter(
        models.DeckCard.deck_id == deck_id,
        models.DeckCard.card_id == card_id
    ).first()
    
    if existing_item:
        if existing_item.count > count:
            existing_item.count -= count
            db.commit()
            db.refresh(existing_item)
            return existing_item
        else:
            db.delete(existing_item)
            db.commit()
            return None
    return None
