from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import models, schemas
from ..database import SessionLocal
from ..crud import decks as crud_decks

router = APIRouter(
    prefix="/decks",
    tags=["decks"]
)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 덱 생성 API
@router.post("/", response_model=schemas.Deck)
def create_deck(deck: schemas.DeckCreate, db: Session = Depends(get_db)):
    """
    새로운 덱을 생성합니다.
    """
    return crud_decks.create_deck(db=db, deck=deck)

# 덱 목록 조회 API
@router.get("/", response_model=List[schemas.Deck])
def read_decks(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    생성된 덱 목록을 조회합니다. (Pagination 포함)
    """
    decks = crud_decks.get_decks(db, skip=skip, limit=limit)
    return decks

# 특정 덱 조회 API
@router.get("/{deck_id}", response_model=schemas.Deck)
def read_deck(deck_id: int, db: Session = Depends(get_db)):
    """
    ID를 통해 특정 덱의 상세 정보를 조회합니다.
    """
    db_deck = crud_decks.get_deck(db, deck_id=deck_id)
    if db_deck is None:
        raise HTTPException(status_code=404, detail="Deck not found")
    return db_deck

# 덱에 카드 추가 API
@router.post("/{deck_id}/cards/{card_id}", response_model=schemas.DeckCard)
def add_card_to_deck(deck_id: int, card_id: int, count: int = 1, db: Session = Depends(get_db)):
    """
    특정 덱에 카드를 추가합니다.
    """
    return crud_decks.add_card_to_deck(db, deck_id=deck_id, card_id=card_id, count=count)
