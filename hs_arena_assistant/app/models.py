from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

# Card 모델 정의
class Card(Base):
    __tablename__ = "cards"

    id = Column(Integer, primary_key=True, index=True)
    hs_id = Column(String, unique=True, index=True)   # JSON id
    dbf_id = Column(Integer, index=True, nullable=True)
    name = Column(String, index=True)
    card_class = Column(String, index=True, nullable=True)
    cost = Column(Integer, nullable=True)
    attack = Column(Integer, nullable=True)
    health = Column(Integer, nullable=True)
    type = Column(String, nullable=True)
    race = Column(String, nullable=True)
    races = Column(Text, nullable=True)
    mechanics = Column(Text, nullable=True)
    set = Column(String, nullable=True)
    spell_school = Column(String, nullable=True)
    text = Column(Text, nullable=True)
    raw_json = Column(Text, nullable=True)

# Deck 모델 정의
class Deck(Base):
    __tablename__ = "decks"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    hero_class = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    cards = relationship("DeckCard", back_populates="deck", cascade="all, delete-orphan")

# DeckCard 모델 정의 (Many-to-Many 관계 테이블)
class DeckCard(Base):
    __tablename__ = "deck_cards"

    id = Column(Integer, primary_key=True, index=True)
    deck_id = Column(Integer, ForeignKey("decks.id", ondelete="CASCADE"), nullable=False)
    card_id = Column(Integer, ForeignKey("cards.id"), nullable=False)
    count = Column(Integer, default=1, nullable=False)

    deck = relationship("Deck", back_populates="cards")
    card = relationship("Card")

# ArenaSession 모델 정의
class ArenaSession(Base):
    __tablename__ = "arena_sessions"

    id = Column(Integer, primary_key=True, index=True)
    hero_class = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    note = Column(Text, nullable=True)

    picks = relationship("ArenaPick", back_populates="session", cascade="all, delete-orphan")

# ArenaPick 모델 정의
class ArenaPick(Base):
    __tablename__ = "arena_picks"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("arena_sessions.id", ondelete="CASCADE"), nullable=False)
    pick_number = Column(Integer, nullable=False)
    candidate_1_id = Column(Integer, ForeignKey("cards.id"), nullable=False)
    candidate_2_id = Column(Integer, ForeignKey("cards.id"), nullable=False)
    candidate_3_id = Column(Integer, ForeignKey("cards.id"), nullable=False)
    chosen_card_id = Column(Integer, ForeignKey("cards.id"), nullable=True)
    model_suggested = Column(String, nullable=True)
    model_reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("ArenaSession", back_populates="picks")
    candidate_1 = relationship("Card", foreign_keys=[candidate_1_id])
    candidate_2 = relationship("Card", foreign_keys=[candidate_2_id])
    candidate_3 = relationship("Card", foreign_keys=[candidate_3_id])
    chosen_card = relationship("Card", foreign_keys=[chosen_card_id])
