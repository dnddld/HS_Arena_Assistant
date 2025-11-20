from typing import List, Dict, Any
import json
from ..models import Card

def analyze_deck(cards: List[Card]) -> Dict[str, Any]:
    """
    덱을 분석하여 마나 커브, 종족 분포, 주문/하수인 비율 등을 반환
    """
    mana_curve = {str(i): 0 for i in range(11)}  # 0~10+
    type_counts = {}
    tribe_counts = {}
    mechanics_counts = {}
    
    draw_count = 0
    aoe_count = 0
    single_removal_count = 0
    
    for card in cards:
        # 마나 커브
        cost = card.cost if card.cost is not None else 0
        if cost >= 10:
            mana_curve["10"] += 1
        else:
            mana_curve[str(cost)] += 1
            
        # 타입 카운트
        card_type = card.type
        if card_type:
            type_counts[card_type] = type_counts.get(card_type, 0) + 1
            
        # 종족 카운트
        if card.race:
            tribe_counts[card.race] = tribe_counts.get(card.race, 0) + 1
        
        if card.races:
            try:
                races_list = json.loads(card.races)
                for r in races_list:
                    tribe_counts[r] = tribe_counts.get(r, 0) + 1
            except:
                pass
                
        # 메카닉 카운트
        if card.mechanics:
            try:
                mechs = json.loads(card.mechanics)
                for m in mechs:
                    mechanics_counts[m] = mechanics_counts.get(m, 0) + 1
            except:
                pass

        # 키워드 분석 (간단한 텍스트 기반)
        text = (card.text or "").lower()
        
        # 드로우
        if "draw" in text:
            draw_count += 1
            
        # 광역기 (매우 단순한 규칙)
        if "all minions" in text or "all enemy minions" in text:
            aoe_count += 1
            
        # 단일 제압기
        if "destroy a minion" in text or "deal" in text and "damage" in text:
            # 광역기가 아닌 경우에만 단일 제압기로 간주 (정확도는 낮음)
            if "all" not in text:
                single_removal_count += 1

    # 요약 텍스트 생성
    summary_parts = []
    
    # 2코스트 이하 하수인 체크
    low_cost_minions = mana_curve.get("1", 0) + mana_curve.get("2", 0)
    if low_cost_minions < 5:
        summary_parts.append("초반 하수인이 부족합니다.")
    
    if draw_count < 3:
        summary_parts.append("드로우 수단이 부족합니다.")
        
    if aoe_count == 0:
        summary_parts.append("광역기가 없습니다.")

    summary_text = " ".join(summary_parts) if summary_parts else "덱 밸런스가 양호합니다."

    return {
        "mana_curve": mana_curve,
        "type_counts": type_counts,
        "tribe_counts": tribe_counts,
        "mechanics_counts": mechanics_counts,
        "special_counts": {
            "draw": draw_count,
            "aoe": aoe_count,
            "single_removal": single_removal_count
        },
        "summary_text": summary_text
    }
