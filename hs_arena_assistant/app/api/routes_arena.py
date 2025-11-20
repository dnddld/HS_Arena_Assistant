from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import models, schemas
from ..database import SessionLocal
from ..crud import cards as crud_cards
from ..core import deck_analyzer, arena_scorer, llm_prompter, llm_client

router = APIRouter(
    prefix="/arena",
    tags=["arena"]
)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 카드 추천 API
@router.post("/recommend", response_model=schemas.ArenaRecommendationResponse)
async def recommend_card(request: schemas.ArenaRecommendationRequest, db: Session = Depends(get_db)):
    """
    현재 덱 상황과 3장의 후보 카드를 기반으로 최적의 카드를 추천합니다.
    """
    # 1. 덱 카드 조회
    deck_cards = crud_cards.get_cards_by_hs_ids(db, request.deck_card_ids)
    
    # 2. 후보 카드 조회
    candidates = crud_cards.get_cards_by_hs_ids(db, request.candidate_ids)
    
    if not candidates:
        raise HTTPException(status_code=404, detail="Candidate cards not found")
    
    if len(candidates) != 3:
         # 실제로는 3장이 아닐 수도 있지만, 투기장은 보통 3장
         pass

    # 3. 덱 분석
    deck_analysis = deck_analyzer.analyze_deck(deck_cards)
    
    # 4. 후보 카드 점수 계산 및 정렬
    candidate_scores = arena_scorer.rank_candidates_for_arena(candidates, deck_cards, deck_analysis)
    
    # 5. LLM 프롬프트 생성
    prompt = llm_prompter.build_arena_prompt(deck_analysis, candidate_scores)
    
    # 6. LLM 호출 (현재는 더미)
    llm_response = await llm_client.call_llm(prompt)
    
    # 응답 파싱 (더미 구현에 맞춰서 간단히 처리)
    # 실제로는 LLM 응답 포맷을 더 정교하게 파싱해야 함
    best_card = candidates[0] # fallback
    reason = llm_response
    
    # 점수가 가장 높은 카드를 베스트로 선정 (LLM 의견보다 점수 로직 우선시하는 경우)
    # 여기서는 점수 1등을 베스트로 함
    best_candidate_info = candidate_scores[0]
    best_card_id = best_candidate_info["hs_id"]
    best_card_name = best_candidate_info["name"]
    
    # LLM 응답에서 이유 추출 (간단히)
    lines = llm_response.split("\n")
    reason_line = next((line for line in lines if line.startswith("이유:")), "")
    reason = reason_line.replace("이유:", "").strip() if reason_line else llm_response

    return schemas.ArenaRecommendationResponse(
        best_card_id=best_card_id,
        best_card_name=best_card_name,
        reason=reason,
        deck_summary=deck_analysis["summary_text"],
        candidate_scores=[schemas.CandidateScore(**cs) for cs in candidate_scores]
    )
