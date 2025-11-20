from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime

# Card 스키마
class CardBase(BaseModel):
    hs_id: str
    dbf_id: Optional[int] = None
    name: str
    card_class: Optional[str] = None
    cost: Optional[int] = None
    attack: Optional[int] = None
    health: Optional[int] = None
    type: Optional[str] = None
    race: Optional[str] = None
    races: Optional[str] = None
    mechanics: Optional[str] = None
    set: Optional[str] = None
    spell_school: Optional[str] = None
    text: Optional[str] = None

class Card(CardBase):
    id: int
    
    class Config:
        from_attributes = True

# DeckCard 스키마
class DeckCardBase(BaseModel):
    card_id: int
    count: int

class DeckCard(DeckCardBase):
    id: int
    card: Card

    class Config:
        from_attributes = True

# Deck 스키마
class DeckBase(BaseModel):
    name: str
    hero_class: str

class DeckCreate(DeckBase):
    pass

class Deck(DeckBase):
    id: int
    created_at: datetime
    updated_at: datetime
    cards: List[DeckCard] = []

    class Config:
        from_attributes = True

# Arena 관련 스키마
class ArenaRecommendationRequest(BaseModel):
    deck_card_ids: List[str]
    candidate_ids: List[str]

class CandidateScore(BaseModel):
    hs_id: str
    name: Optional[str] = None
    total_score: float
    base_score: Optional[float] = None
    synergy_bonus: Optional[float] = None
    explanation: Optional[str] = None

class ArenaRecommendationResponse(BaseModel):
    best_card_id: str
    best_card_name: str
    reason: str
    deck_summary: str
    candidate_scores: List[CandidateScore]
