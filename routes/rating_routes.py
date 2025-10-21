from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from database.database import EngineConn
from models.models import Rating
from services.rating_service import (
    export_recent_ratings_csv,
    insert_dummy_ratings_logic
)
from datetime import datetime, timedelta
from fastapi.responses import JSONResponse
from recommender.sgs.sgs_recommender import get_productIds_by_sgs
from recommender.ibcf.ibcf_recommender import get_productIds_by_ibcf
from recommender.lightFM.lightFM_recommender import get_productIds_by_lightFM

router = APIRouter()

engine = EngineConn()

# 요청마다 세션 생성
def get_db():
    db = engine.get_session()
    try:
        yield db
    finally:
        db.close()


@router.get("/")
def read_root(db: Session = Depends(get_db)):
    try:
        db_time = db.execute(text("SELECT NOW()")).scalar()
        rating = db.query(Rating).first()
        return {
            "status": "ok",
            "db_time": str(db_time),
            "sample_rating": {
                "rating_id": rating.rating_id if rating else None,
                "user_id": rating.user_id if rating else None,
                "product_id": rating.product_id if rating else None,
                "score": rating.score if rating else None
            }
        }
    except Exception as e:
        return {"status": "error", "detail": str(e)}


@router.get("/recent")
def get_recent_ratings(db: Session = Depends(get_db)):
    try:
        seven_days_ago = datetime.now() - timedelta(days=7)
        recent_ratings = (
            db.query(Rating)
            .filter(Rating.created_at >= seven_days_ago)
            .all()
        )

        return {
            "status": "ok",
            "count": len(recent_ratings),
            "ratings": [
                {
                    "rating_id": r.rating_id,
                    "user_id": r.user_id,
                    "product_id": r.product_id,
                    "score": r.score,
                    "created_at": str(r.created_at)
                } for r in recent_ratings
            ]
        }
    except Exception as e:
        return {"status": "error", "detail": str(e)}

@router.get("/sgs/{top_n}")
def get_productIds_sgs(top_n: int):
    top_product_ids = get_productIds_by_sgs(top_n)
    return JSONResponse(content={"top_product_ids": top_product_ids})

@router.get("/ibcf/{product_id}/{top_n}")
def get_prdouctIds_ibcf(product_id: int , top_n: int):
    top_product_ids = get_productIds_by_ibcf(product_id,top_n)
    return JSONResponse(content={"top_product_ids": top_product_ids})

@router.get("/lightFM/{user_id}/{top_n}")
def get_productIds_lightFM(user_id: int , top_n: int):
    top_product_ids = get_productIds_by_lightFM(user_id,top_n)
    return JSONResponse(content={"top_product_ids": top_product_ids})

@router.post("/insert_dummy_ratings")
def insert_dummy_ratings(count: int = 200):
    return insert_dummy_ratings_logic(count)
