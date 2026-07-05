"""database.py ― DB 연결 담당 (주소 읽기 → engine/세션 생성 → 요청마다 세션 대여)"""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# DB 주소를 환경변수에서 읽는다 (docker-compose 가 주입). 두 번째 인자는 로컬 실행용 기본값.
# 호스트가 localhost 가 아니라 'db' — 컨테이너끼리는 서비스 이름으로 통신하기 때문.
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://guest:guest@db:5432/guestbook",
)

# engine: DB 연결 관리. pool_pre_ping 으로 죽은 연결을 미리 걸러낸다.
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# 요청마다 세션을 찍어내는 공장, 그리고 모든 모델의 부모 클래스.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """요청 1건마다 세션을 빌려주고 끝나면 닫는다. FastAPI Depends() 와 함께 사용."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
