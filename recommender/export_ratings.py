from datetime import datetime, timedelta
import pandas as pd
import os
from apscheduler.schedulers.blocking import BlockingScheduler
from database.database import EngineConn
from models.models import Rating

engine = EngineConn()

def export_recent_ratings_csv():
    session = engine.get_session()
    try:
        seven_days_ago = datetime.now() - timedelta(days=7)

        # 최근 7일 데이터 조회
        recent_ratings = (
            session.query(Rating)
            .filter(Rating.created_at >= seven_days_ago)
            .order_by(Rating.created_at.desc())
            .all()
        )

        # DataFrame 변환
        df = pd.DataFrame([
            {
                "rating_id": r.rating_id,
                "user_id": r.user_id,
                "product_id": r.product_id,
                "score": r.score,
                "created_at": r.created_at
            } for r in recent_ratings
        ])

        # CSV 저장 경로
        output_dir = os.path.join(os.path.dirname(__file__), "csv_files")
        os.makedirs(output_dir, exist_ok=True)  # 폴더 없으면 생성

        today_str = datetime.now().strftime("%Y-%m-%d")
        file_path = os.path.join(output_dir, f"recent_ratings_{today_str}.csv")

        df.to_csv(file_path, index=False, encoding="utf-8-sig")
        print(f"[{datetime.now()}] CSV 파일 생성 완료: {file_path}")

    except Exception as e:
        print(f"[{datetime.now()}] 에러 발생: {e}")

    finally:
        session.close()

# 스케줄러 설정: 매일 00:00 실행
scheduler = BlockingScheduler()
scheduler.add_job(export_recent_ratings_csv, 'cron', hour=0, minute=0)

print("CSV 스케줄러 시작...")
scheduler.start()