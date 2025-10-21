from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


DB_URL = 'mysql+pymysql://root:yourpassword@223.130.139.76:3306/rating_db'

class EngineConn:
    def __init__(self):
        self.engine = create_engine(
            DB_URL,
            pool_recycle=500,
            pool_pre_ping=True  # 끊긴 연결 자동 재연결
        )
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )

    def get_session(self):
        """요청마다 새로운 Session 반환"""
        return self.SessionLocal()

    def get_connection(self):
        """직접 Connection 반환"""
        return self.engine.connect()