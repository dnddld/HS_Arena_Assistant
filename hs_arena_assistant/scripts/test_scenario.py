import sys
import os
import json
from typing import List

# 프로젝트 루트 경로 추가
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.crud import cards as crud_cards
from app.core import deck_analyzer, arena_scorer, llm_prompter

def test_scenario():
    db = SessionLocal()
    try:
        print("=== 1. 카드 조회 테스트 ===")
        # AV_260 (Sleetbreaker), AV_259 (Irondeep Trogg), AV_268 (Wildpaw Cavern) 등 사용
        # 실제 DB에 있는 카드 중 몇 개를 가져옵니다.
        # load_cards_from_json.py 실행 결과에 따라 카드가 들어있음.
        
        # 임의의 주술사 카드와 중립 카드들 검색
        deck_card_ids = ["AV_260", "AV_259"] # Sleetbreaker, Irondeep Trogg
        
        deck_cards = []
        for cid in deck_card_ids:
            card = crud_cards.get_card_by_hs_id(db, cid)
            if card:
                deck_cards.append(card)
                print(f"덱 카드 로드: {card.name} ({card.cost}코스트, {card.type})")
            else:
                print(f"경고: 카드 {cid}를 찾을 수 없습니다. DB 로딩 상태를 확인하세요.")
                
        if not deck_cards:
            print("테스트를 진행할 덱 카드가 없습니다.")
            return

        print("\n=== 2. 덱 분석 테스트 ===")
        analysis = deck_analyzer.analyze_deck(deck_cards)
        print("마나 커브:", analysis["mana_curve"])
        print("요약:", analysis["summary_text"])
        
        print("\n=== 3. 아레나 추천 테스트 ===")
        # 후보 카드 3장 (임의)
        # CS2_029 (Fireball), EX1_015 (Novice Engineer), AV_268 (Wildpaw Cavern)
        candidate_ids = ["CS2_029", "EX1_015", "AV_268"]
        candidates = []
        for cid in candidate_ids:
            card = crud_cards.get_card_by_hs_id(db, cid)
            if card:
                candidates.append(card)
            else:
                 # DB에 없을 수도 있으니 있는 것 중에서 찾아보자 (limit 3)
                 pass
        
        # 만약 지정된 ID가 없으면 DB에서 아무거나 3장 가져옴
        if len(candidates) < 3:
            print("지정된 후보 카드가 부족하여 DB에서 임의로 3장을 가져옵니다.")
            candidates = crud_cards.get_cards(db, limit=3)
            
        print("후보 카드 목록:")
        for c in candidates:
            print(f"- {c.name} ({c.cost}코스트 {c.type})")
            
        scores = arena_scorer.rank_candidates_for_arena(candidates, deck_cards, analysis)
        
        print("\n[점수 계산 결과]")
        for s in scores:
            print(f"1등 후보: {s['name']}")
            print(f"  - 총점: {s['total_score']} (기본: {s['base_score']}, 시너지: {s['synergy_bonus']})")
            print(f"  - 설명: {s['explanation']}")
            
        print("\n=== 4. 프롬프트 생성 테스트 ===")
        prompt = llm_prompter.build_arena_prompt(analysis, scores)
        print("--- 프롬프트 미리보기 ---")
        print(prompt)
        print("-------------------------")
        
    finally:
        db.close()

if __name__ == "__main__":
    test_scenario()
