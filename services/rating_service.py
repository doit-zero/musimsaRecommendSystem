import os
import pandas as pd
import random
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func
from itertools import product
from database.database import EngineConn
from models.models import Rating
from recommender.sgs import sgs_recommender
from recommender.ibcf import ibcf_recommender
from recommender.lightFM import lightFM_recommender
engine = EngineConn()


def export_recent_ratings_csv():
    session: Session = engine.get_session()
    try:
        seven_days_ago = datetime.now() - timedelta(days=7)
        recent_ratings = (
            session.query(Rating)
            .filter(Rating.created_at >= seven_days_ago)
            .order_by(Rating.created_at.desc())
            .all()
        )

        df = pd.DataFrame([{
            "rating_id": r.rating_id,
            "user_id": r.user_id,
            "product_id": r.product_id,
            "score": r.score,
            "created_at": r.created_at
        } for r in recent_ratings])

        # steam_game_algorithm 으로 추천된 csv 생성
        sgs_recommender.apply_steam_game_score(df)
        
        # ibcf 으로 추천된 csv 생성
        ibcf_recommender.apply_ibcf(df)

        # lightFM으로 생성된 추천 모델 데이터셋 생성
        lightFM_recommender.apply_lightFM(df)

        output_dir = os.path.join(os.path.dirname(__file__), "../csv_files")
        os.makedirs(output_dir, exist_ok=True)
        now_str = datetime.now().strftime("%Y-%m-%d_%H-%M")
        file_path = os.path.join(output_dir, f"recent_ratings_{now_str}.csv")
        df.to_csv(file_path, index=False, encoding="utf-8-sig")

        print(f"[{datetime.now()}] CSV 파일 생성 완료: {file_path}")

    except Exception as e:
        print(f"[{datetime.now()}] CSV 생성 에러: {e}")
    finally:
        session.close()


def insert_dummy_ratings_logic(count: int):
    session: Session = engine.get_session()
    try:
        max_id = session.query(func.max(Rating.rating_id)).scalar() or 0
        existing = session.query(Rating.user_id, Rating.product_id).all()
        existing_set = set(existing)
        possible_combinations = list(product(range(1, 51), range(1, 21)))
        available_combinations = [c for c in possible_combinations if c not in existing_set]

        if not available_combinations:
            return {"status": "error", "detail": "DB에 삽입 가능한 새로운 조합이 없습니다."}

        inserted = 0
        for i in range(min(count, len(available_combinations))):
            user_id, product_id = random.choice(available_combinations)
            available_combinations.remove((user_id, product_id))
            rating = Rating(
                rating_id=max_id + i + 1,
                user_id=user_id,
                product_id=product_id,
                score=round(random.uniform(0, 5), 1),
                created_at=datetime.now() - timedelta(days=random.randint(0, 30)),
                updated_at=datetime.now()
            )
            session.add(rating)
            inserted += 1

        session.commit()
        return {"status": "ok", "message": f"{inserted}개의 임의 데이터를 삽입했습니다."}

    except Exception as e:
        session.rollback()
        return {"status": "error", "detail": str(e)}
    finally:
        session.close()
