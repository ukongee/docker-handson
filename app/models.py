"""models.py ― 테이블 설계도. 방명록이니 표 하나(messages)면 충분하다."""

from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Text

from app.database import Base


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)   # 자동 증가 고유번호
    name = Column(String(50), nullable=False)            # 작성자 (필수)
    content = Column(Text, nullable=False)               # 내용 (필수)
    created_at = Column(DateTime, default=datetime.utcnow)  # 작성 시각 자동 입력
