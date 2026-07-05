# 우리 방명록 앱을 이미지로 만드는 Dockerfile
# requirements를 먼저 설치하면 코드만 수정했을 때 캐시를 활용해 빌드가 빨라집니다.

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# 의존성 먼저 설치 (캐시 활용)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 애플리케이션 코드 복사
COPY ./app ./app

EXPOSE 8000

# 컨테이너 실행 시 FastAPI 서버 시작
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
