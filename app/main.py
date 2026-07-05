"""
main.py ― FastAPI 앱 입구.

  GET  /          방명록 웹 화면(HTML)
  GET  /health    상태 확인 (compose healthcheck 용)
  GET  /messages  목록 조회(JSON)
  POST /messages  새 글 작성(JSON)
"""

import time

from fastapi import Depends, FastAPI, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app import models, schemas

app = FastAPI(title="Docker 핸즈온 · 방명록 API")


@app.on_event("startup")
def on_startup():
    """
    서버 시작 시 messages 테이블 생성.
    depends_on 은 DB '시작'만 보장하고 '접속 준비'는 안 기다리므로, 붙을 때까지 재시도한다.
    (compose healthcheck 로도 막지만 코드에서 한 번 더 방어)
    """
    last_error = None
    for attempt in range(1, 11):  # 2초 간격 최대 10회
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            Base.metadata.create_all(bind=engine)
            print(f"[startup] DB 연결 성공 (시도 {attempt}회) · 테이블 준비 완료")
            return
        except Exception as e:
            last_error = e
            print(f"[startup] DB 대기 중... (시도 {attempt}/10)")
            time.sleep(2)
    raise RuntimeError(f"DB 연결 실패: {last_error}")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/messages", response_model=list[schemas.MessageOut])
def list_messages(db: Session = Depends(get_db)):
    """저장된 방명록을 최신순으로 반환."""
    return db.query(models.Message).order_by(models.Message.id.desc()).all()


@app.post("/messages", response_model=schemas.MessageOut, status_code=201)
def create_message(payload: schemas.MessageCreate, db: Session = Depends(get_db)):
    """새 글 작성: add → commit → refresh(id·created_at 채우기)."""
    message = models.Message(name=payload.name, content=payload.content)
    db.add(message)
    db.commit()
    db.refresh(message)
    return message


@app.get("/", response_class=HTMLResponse)
def index(db: Session = Depends(get_db)):
    """별도 템플릿 엔진 없이 문자열로 만든 최소 방명록 화면."""
    messages = db.query(models.Message).order_by(models.Message.id.desc()).all()

    if messages:
        items = "".join(
            f"<li><b>{m.name}</b> · <span class='t'>{m.created_at:%Y-%m-%d %H:%M}</span>"
            f"<br>{m.content}</li>"
            for m in messages
        )
    else:
        items = "<li class='empty'>아직 글이 없어요. 첫 방명록을 남겨보세요!</li>"

    return f"""
    <!doctype html>
    <html lang="ko">
    <head>
      <meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <title>Docker 핸즈온 · 방명록</title>
      <style>
        body {{ font-family: system-ui, sans-serif; max-width: 640px;
                margin: 40px auto; padding: 0 16px; color: #1f2937; }}
        h1 {{ font-size: 22px; }}
        form {{ display: flex; flex-direction: column; gap: 8px; margin: 20px 0; }}
        input, textarea {{ padding: 10px; border: 1px solid #d1d5db; border-radius: 8px;
                           font-size: 14px; }}
        button {{ padding: 10px; background: #2f88ff; color: #fff; border: 0;
                  border-radius: 8px; font-size: 15px; cursor: pointer; }}
        ul {{ list-style: none; padding: 0; }}
        li {{ background: #f8fafc; border: 1px solid #e5e7eb; border-radius: 8px;
              padding: 12px; margin-bottom: 8px; line-height: 1.5; }}
        .t {{ color: #9ca3af; font-size: 12px; }}
        .empty {{ color: #9ca3af; text-align: center; }}
      </style>
    </head>
    <body>
      <h1>🐳 도커 방명록</h1>
      <p>이 데이터는 PostgreSQL <b>볼륨</b>에 저장돼요. 컨테이너를 껐다 켜도 남아있는지 확인해보세요!</p>
      <form action="/messages-form" method="post">
        <input name="name" placeholder="이름" required maxlength="50">
        <textarea name="content" placeholder="한 마디 남기기" required maxlength="500"></textarea>
        <button type="submit">남기기</button>
      </form>
      <ul>{items}</ul>
    </body>
    </html>
    """


# 브라우저 <form> 은 JSON이 아니라 폼 형식으로 보내므로 /messages(JSON) 와 분리한 엔드포인트.
@app.post("/messages-form")
def create_message_form(
    name: str = Form(...),
    content: str = Form(...),
    db: Session = Depends(get_db),
):
    """웹 폼 제출 → 저장 후 홈(/)으로 리다이렉트."""
    db.add(models.Message(name=name, content=content))
    db.commit()
    return RedirectResponse(url="/", status_code=303)  # 303: 새로고침 재전송 방지
