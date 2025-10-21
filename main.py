from fastapi import FastAPI
from routes.rating_routes import router as rating_router
from utils.scheduler import start_scheduler

app = FastAPI()

# 라우트 등록
app.include_router(rating_router)

# 서버 시작 시 스케줄러 실행
@app.on_event("startup")
def on_startup():
    start_scheduler()
