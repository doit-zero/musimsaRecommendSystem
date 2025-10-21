from sqlalchemy import Column, Integer, BigInteger, TIMESTAMP
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Rating(Base):
    __tablename__ = "rating"

    rating_id = Column(BigInteger, primary_key=True)
    user_id = Column(BigInteger)
    product_id = Column(BigInteger)
    score = Column(Integer)
    created_at = Column(TIMESTAMP)
    updated_at = Column(TIMESTAMP)