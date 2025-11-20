from fastapi import FastAPI
from .database import engine, Base
from .api import routes_cards, routes_decks, routes_arena

# 테이블 생성 (개발용)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="HS Arena Assistant",
    description="하스스톤 투기장 덱 추천 및 분석 API",
    version="0.1.0"
)

# 라우터 등록
app.include_router(routes_cards.router)
app.include_router(routes_decks.router)
app.include_router(routes_arena.router)

@app.get("/")
def read_root():
    return {"message": "HS Arena Assistant API is running!"}
