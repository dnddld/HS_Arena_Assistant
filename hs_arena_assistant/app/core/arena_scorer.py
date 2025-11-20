from typing import List, Dict, Any
from ..models import Card

def score_card_for_arena(card: Card, deck_cards: List[Card], analysis: Dict[str, Any]) -> Dict[str, Any]:
    """
    주어진 카드에 대해 아레나 점수를 계산하고 이유를 설명합니다.
    """
    base_score = 0.0
    synergy_bonus = 0.0
    explanation_parts = []
    
    # 1. 기본 점수 (매우 단순화된 로직)
    if card.type == "MINION":
        attack = card.attack or 0
        health = card.health or 0
        cost = card.cost or 0
        
        # 바닐라 스탯 기준 점수 (공체합 / 코스트*2) * 10 비슷하게..
        # 예: 4/5 4코 -> 9 / 8 -> 1.125 -> * 5 -> 5.6 + 기본점수
        stat_value = attack + health
        cost_value = (cost * 2) + 1
        
        base_score = (stat_value / cost_value) * 5 + 3 # 대략 5~8점 사이 나오도록
        
        # 키워드 가산점
        text = (card.text or "").lower()
        if "taunt" in text:
            base_score += 0.5
            explanation_parts.append("도발")
        if "rush" in text:
            base_score += 0.5
            explanation_parts.append("속공")
        if "divine shield" in text:
            base_score += 1.0
            explanation_parts.append("천상의 보호막")
            
    elif card.type == "SPELL":
        # 주문은 평가가 어렵지만 대략 6점으로 시작
        base_score = 6.0
        text = (card.text or "").lower()
        
        if "deal" in text and "damage" in text:
            base_score += 1.0
            explanation_parts.append("피해")
        if "draw" in text:
            base_score += 0.5
            explanation_parts.append("드로우")
            
    elif card.type == "WEAPON":
        base_score = 7.0 # 무기는 투기장에서 보통 좋음
        explanation_parts.append("무기")
        
    else:
        base_score = 5.0
        
    # 2. 덱 분석 기반 시너지/보정
    
    # 마나 커브 보정
    mana_curve = analysis.get("mana_curve", {})
    cost = str(card.cost) if card.cost is not None else "0"
    if card.cost is not None and card.cost >= 10:
        cost = "10"
        
    current_count = mana_curve.get(str(cost), 0)
    
    # 2코스트 이하가 부족한데 2코스트 카드라면
    if card.cost is not None and card.cost <= 2:
        low_cost_count = mana_curve.get("1", 0) + mana_curve.get("2", 0)
        if low_cost_count < 5:
            synergy_bonus += 1.0
            explanation_parts.append("초반 곡선 보완")
            
    # 드로우가 부족한데 드로우 카드라면
    if analysis["special_counts"]["draw"] < 3 and "draw" in (card.text or "").lower():
        synergy_bonus += 1.0
        explanation_parts.append("부족한 드로우 보충")
        
    # 종족 시너지 (단순 예시: 정령이 3장 이상이면 정령 시너지 카드 점수 업)
    # 여기선 구현 생략하고 단순화
    
    total_score = base_score + synergy_bonus
    
    explanation = ", ".join(explanation_parts)
    if not explanation:
        explanation = "무난한 선택"
        
    return {
        "card_id": card.id,
        "hs_id": card.hs_id,
        "name": card.name,
        "base_score": round(base_score, 1),
        "synergy_bonus": round(synergy_bonus, 1),
        "total_score": round(total_score, 1),
        "explanation": explanation
    }

def rank_candidates_for_arena(
    candidates: List[Card],
    deck_cards: List[Card],
    analysis: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """
    후보 카드 리스트를 점수 순으로 정렬하여 반환
    """
    scored_candidates = []
    for card in candidates:
        score_info = score_card_for_arena(card, deck_cards, analysis)
        scored_candidates.append(score_info)
        
    # 점수 내림차순 정렬
    scored_candidates.sort(key=lambda x: x["total_score"], reverse=True)
    
    return scored_candidates
