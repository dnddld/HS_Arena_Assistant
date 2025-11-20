async def call_llm(prompt: str) -> str:
    """
    현재는 더미 구현으로, prompt를 받아서 더미 응답을 반환합니다.
    나중에 실제 LLM API 호출 로직으로 교체될 예정입니다.
    """
    # 더미 응답 생성 로직
    # 프롬프트에서 첫 번째 카드를 찾아서 추천하는 척 함
    import re
    
    match = re.search(r"1\. ([^(]+)", prompt)
    first_card_name = match.group(1).strip() if match else "Unknown Card"
    
    response = f"""추천: {first_card_name}
이유: 이 카드는 현재 덱의 마나 커브를 보완해주며, 준수한 기본 스탯을 가지고 있어 필드 싸움에 유리합니다. 또한 덱에 부족한 요소를 채워줄 수 있는 좋은 선택입니다."""
    
    return response
