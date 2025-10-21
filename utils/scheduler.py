from apscheduler.schedulers.background import BackgroundScheduler
from services.rating_service import export_recent_ratings_csv
from datetime import datetime

scheduler = BackgroundScheduler()

def start_scheduler():
    export_recent_ratings_csv()  # 서버 시작 직후 한 번 실행
    scheduler.add_job(export_recent_ratings_csv, 'interval', minutes=10)
    scheduler.start()
    print(f"[{datetime.now()}] CSV 스케줄러 시작 완료 (10분 간격)")