import json
import sys
import os
from sqlalchemy.orm import Session
from typing import List, Dict, Any

# 프로젝트 루트 경로 추가 (모듈 import를 위해)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, engine, Base
from app.models import Card

def load_json_data(file_path: str) -> List[Dict[str, Any]]:
    """JSON 파일을 읽어서 리스트로 반환"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: File not found at {file_path}")
        return []

def parse_card_data(card_data: Dict[str, Any]) -> Card:
    """JSON 카드 데이터를 Card 모델로 변환"""
    # races 리스트를 JSON 문자열로 변환
    races_str = None
    if "races" in card_data and card_data["races"]:
        races_str = json.dumps(card_data["races"])
        
    # mechanics 리스트를 JSON 문자열로 변환
    mechanics_str = None
    if "mechanics" in card_data and card_data["mechanics"]:
        mechanics_str = json.dumps(card_data["mechanics"])
    
    return Card(
        hs_id=card_data.get("id"),
        dbf_id=card_data.get("dbfId"),
        name=card_data.get("name"),
        card_class=card_data.get("cardClass"),
        cost=card_data.get("cost"),
        attack=card_data.get("attack"),
        health=card_data.get("health"),
        type=card_data.get("type"),
        race=card_data.get("race"),
        races=races_str,
        mechanics=mechanics_str,
        set=card_data.get("set"),
        spell_school=card_data.get("spellSchool"),
        text=card_data.get("text"),
        raw_json=json.dumps(card_data) # 원본 JSON 저장
    )

def main():
    # DB 테이블 생성 (없으면)
    Base.metadata.create_all(bind=engine)
    
    # JSON 파일 경로 (프로젝트 루트에 있다고 가정)
    json_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "all_cards.json")
    
    # 파일이 없으면 더미 데이터 생성 (테스트용)
    if not os.path.exists(json_path):
        print(f"Warning: {json_path} not found. Creating dummy data for testing.")
        dummy_cards = [
            {
                "id": "CS2_029",
                "dbfId": 100,
                "name": "Fireball",
                "cardClass": "MAGE",
                "cost": 4,
                "type": "SPELL",
                "text": "Deal 6 damage.",
                "set": "CORE"
            },
            {
                "id": "EX1_015",
                "dbfId": 200,
                "name": "Novice Engineer",
                "cardClass": "NEUTRAL",
                "cost": 2,
                "attack": 1,
                "health": 1,
                "type": "MINION",
                "text": "Battlecry: Draw a card.",
                "mechanics": ["BATTLECRY"],
                "set": "CORE"
            },
             {
                "id": "AV_260",
                "dbfId": 300,
                "name": "Sleetbreaker",
                "cardClass": "SHAMAN",
                "cost": 2,
                "attack": 3,
                "health": 2,
                "type": "MINION",
                "race": "ELEMENTAL",
                "text": "Battlecry: Add a Windchill to your hand.",
                "mechanics": ["BATTLECRY"],
                "set": "ALTERAC_VALLEY"
            },
            {
                "id": "AV_259", 
                "name": "Irondeep Trogg",
                "cardClass": "NEUTRAL",
                "cost": 1,
                "attack": 1,
                "health": 2,
                "type": "MINION",
                "text": "After your opponent casts a spell, summon another Irondeep Trogg.",
                "set": "ALTERAC_VALLEY"
            },
            {
                "id": "AV_268", 
                "name": "Wildpaw Cavern",
                "cardClass": "SHAMAN",
                "cost": 4,
                "type": "SPELL",
                "text": "Summon a 3/4 Elemental with Freeze. Repeat at the start of your next 3 turns.",
                "set": "ALTERAC_VALLEY"
            }
        ]
        # 더미 데이터 저장
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(dummy_cards, f, indent=2)
            
    cards_data = load_json_data(json_path)
    if not cards_data:
        print("No card data loaded.")
        return

    db = SessionLocal()
    try:
        count = 0
        for card_json in cards_data:
            # 이미 존재하는지 확인
            hs_id = card_json.get("id")
            if not hs_id:
                continue
                
            existing_card = db.query(Card).filter(Card.hs_id == hs_id).first()
            if existing_card:
                print(f"Skipping existing card: {hs_id}")
                continue
                
            card_obj = parse_card_data(card_json)
            db.add(card_obj)
            count += 1
            
            # 100개마다 커밋
            if count % 100 == 0:
                db.commit()
                print(f"Inserted {count} cards...")
        
        db.commit()
        print(f"Successfully inserted {count} new cards.")
        
    except Exception as e:
        print(f"Error occurred: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()
