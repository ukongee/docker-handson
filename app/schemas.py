"""schemas.py ― API 입출력 형식(Pydantic). models=DB 저장 모양, schemas=주고받는 모양."""

from datetime import datetime

from pydantic import BaseModel, Field


class MessageCreate(BaseModel):
    """작성 요청 Body. Field(...) 의 ... 는 필수, min/max_length 로 길이 검증."""

    name: str = Field(..., min_length=1, max_length=50, description="작성자 이름")
    content: str = Field(..., min_length=1, max_length=500, description="방명록 내용")


class MessageOut(BaseModel):
    """응답 형식."""

    id: int
    name: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True  # SQLAlchemy 객체를 그대로 이 스키마로 변환 허용
