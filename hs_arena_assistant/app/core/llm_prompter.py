from typing import List, Dict, Any

def build_arena_prompt(deck_analysis: Dict[str, Any], candidate_scores: List[Dict[str, Any]]) -> str:
    """
    LLM에 보낼 한국어 프롬프트 문자열 생성.
    """
    deck_summary = deck_analysis.get("summary_text", "")
    
    candidates_text = []
    for i, cand in enumerate(candidate_scores):
        candidates_text.append(
            f"{i+1}. {cand['name']} (점수: {cand['total_score']}): {cand['explanation']}"
        )
    candidates_block = "\n".join(candidates_text)
    
    prompt = f"""
현재 하스스톤 투기장 덱 상황:
{deck_summary}

세 장의 카드 중 하나를 선택해야 합니다:
{candidates_block}

가장 추천하는 카드 하나를 고르고, 그 이유를 2~3문장으로 설명해주세요.
형식:
추천: [카드이름]
이유: [설명]
"""
    return prompt.strip()
