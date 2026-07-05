# 🐳 Docker 핸즈온 — 방명록 API로 배우는 컨테이너

> **읽으면서 그대로 따라치기만 하면** 도커 핵심 5단계가 손에 익는 실습입니다.
> 예제 앱은 **방명록(Guestbook)** — 글을 남기고, 컨테이너를 껐다 켜도 데이터가 살아있는지
> 직접 실행하면서 "볼륨 = 데이터 영속성"을 체감합니다.

### 🎯 오늘 실습 목표

- Docker 이미지 직접 빌드하기
- 컨테이너 실행 및 볼륨 확인하기
- Docker Compose로 여러 컨테이너 실행하기
- `docker-compose.yml` 구조 이해하기

---

## 📚 이 실습에서 배우는 것

세션에서 배운 개념을 **직접 손으로** 확인합니다.

| 단계 | 무엇을 | 배우는 개념 |
|:---:|---|---|
| **0** | 준비물 설치·확인 | Docker Desktop, 터미널 |
| **1** | 도커 허브 이미지 실행 | `image` `container` `port` `pull/run` |
| **2** | Dockerfile로 내 앱 이미지 만들기 | `FROM/COPY/RUN/CMD` · 레이어 캐싱 |
| **3** | Compose로 앱 + DB 함께 띄우기 | `services` `depends_on` `network` `.env` |
| **4** | 볼륨 + Hot Reload | 데이터 영속성 · 바인드 마운트 · `--reload` |
| **5** | Docker Compose Watch (심화) | `sync` / `rebuild` |

> 💡 도커의 개념(왜 쓰는가, VM vs 컨테이너, 아파트 비유 등)이 더 궁금하면
> [`docs/CONCEPTS.md`](docs/CONCEPTS.md) 를 먼저 읽고 오세요. 실습만 해도 됩니다.

---

## 🗂 프로젝트 구조

먼저 우리가 만질 파일들이 뭔지 지도부터 봅니다.

```
docker-handson/
├── README.md              ← 지금 보는 이 실습 가이드
├── Dockerfile             ← [2단계] 내 앱을 이미지로 굽는 설계도
├── docker-compose.yml     ← [3~5단계] 앱 + DB를 한 번에 정의
├── requirements.txt       ← 파이썬 라이브러리 목록
├── .env.example           ← 환경변수 템플릿 (복사해서 .env 만들기)
├── .gitignore             ← 깃에 안 올릴 것 (.env 포함!)
├── .dockerignore          ← 이미지에 안 넣을 것 (.env 포함!)
├── app/                   ← 방명록 FastAPI 앱 소스코드
│   ├── __init__.py        ← app 을 패키지로 만들어주는 파일
│   ├── main.py            ← 앱 입구 + API 라우트 + 웹 화면
│   ├── database.py        ← DB 연결 담당
│   ├── models.py          ← 테이블 설계도 (messages)
│   └── schemas.py         ← API 입출력 형식
└── docs/
    ├── CONCEPTS.md        ← 개념 정리 (세션 복습용)
    └── TROUBLESHOOTING.md ← 에러 날 때 해결법 (포트 충돌 등)
```

> **모든 코드 파일에는 한 줄 한 줄 한국어 주석**이 달려 있습니다.
> 파일을 열어보면서 "이 줄이 왜 있는지"를 함께 이해하세요.

---

## 0단계 · 준비물

### 0-1. Docker Desktop 설치

- [Docker Desktop 다운로드](https://www.docker.com/products/docker-desktop/) → 설치 후 **실행**(고래 아이콘이 떠 있어야 함).

### 0-2. 설치 확인

터미널을 열고 아래를 칩니다. 버전이 나오면 성공.

```bash
docker --version
docker compose version
```

**예상 출력** (버전 숫자는 달라도 됨):

```
Docker version 27.5.0, build a187fa5d2d
Docker Compose version v2.31.0
```

> ⚠️ `Cannot connect to the Docker daemon` 이 뜨면 Docker Desktop이 안 켜진 겁니다. 앱을 실행하세요.

### 0-3. 이 저장소 받기

```bash
git clone <이-저장소-주소> docker-handson
cd docker-handson
```

이제 준비 끝. 위에서부터 순서대로 따라오면 됩니다.

---

## 1단계 · 도커 허브 이미지 실행하기

> 🎯 **목표**: 남이 만든 이미지를 받아서 컨테이너로 띄워본다.
> **개념**: `이미지`(설계도) → `컨테이너`(설계도로 지은 집), 그리고 `포트 매핑`.

우리 코드를 만들기 전에, 먼저 **완성된 웹서버(nginx)** 를 받아서 실행해 봅니다.
직접 설치할 필요 없이 "받아서 바로 띄우면 끝"인 걸 체감하는 단계예요.

### 1-1. 이미지 받기

```bash
docker pull nginx:latest
```

> `docker pull` = 도커 허브(이미지계의 깃허브)에서 이미지를 내려받기.

### 1-2. 받은 이미지 확인

```bash
docker images
```

**예상 출력**:

```
REPOSITORY   TAG       IMAGE ID       CREATED       SIZE
nginx        latest    abc123def456   2 weeks ago   188MB
```

### 1-3. 컨테이너 실행 (포트 매핑)

```bash
docker run -d -p 8080:80 --name my-nginx nginx:latest
```

한 줄이지만 옵션마다 뜻이 있습니다:

| 조각 | 뜻 |
|---|---|
| `-d` | 백그라운드(detached)로 실행 — 터미널을 안 잡아먹음 |
| `-p 8080:80` | **호스트 8080 → 컨테이너 80** 으로 길을 터줌 (왼쪽=내 PC, 오른쪽=컨테이너) |
| `--name my-nginx` | 컨테이너에 이름 붙이기 (나중에 끄고 지울 때 편함) |
| `nginx:latest` | 어떤 이미지로 만들지 |

> 🏢 **아파트 비유**: `-p 8080:80` = "공동현관 8080번을 우리 집 80호에 연결".
> 바깥에서 `localhost:8080` 초인종을 누르면 → 컨테이너 안 80번 웹서버가 응답.

### 1-4. 브라우저로 확인

브라우저에서 **http://localhost:8080** 접속 → **"Welcome to nginx!"** 가 보이면 성공! 🎉

실행 중인 컨테이너도 확인해 봅니다:

```bash
docker ps
```

### 1-5. 정리(중요!)

실습이 끝난 컨테이너는 꼭 정리합니다. 안 그러면 다음 단계에서 포트가 겹쳐요.

```bash
docker stop my-nginx     # 멈추기
docker rm my-nginx       # 삭제하기
```

> ✅ **1단계에서 배운 것**: 이미지를 `pull` 해서 `run` 하면 컨테이너가 뜬다.
> `-p`로 포트를 연결해야 브라우저에서 접속할 수 있다.

---

## 2단계 · Dockerfile로 내 앱 이미지 만들기

> 🎯 **목표**: 우리 방명록 앱(`app/`)을 나만의 이미지로 굽는다.
> **개념**: `Dockerfile` = "깡통 노트북 세팅 순서를 코드로 적은 것".

1단계에서 쓴 nginx는 남이 만든 이미지였죠. 이번엔 **우리 코드**로 이미지를 만듭니다.

### 2-1. Dockerfile 열어보기

프로젝트 루트의 [`Dockerfile`](Dockerfile)을 열어보세요. 핵심만 추리면:

```dockerfile
FROM python:3.11-slim          # ① 경량 파이썬 베이스 이미지
WORKDIR /app                   # ② 작업 폴더 지정
COPY requirements.txt .        # ③ 의존성 목록만 먼저 복사  ★캐시 최적화 포인트
RUN pip install --no-cache-dir -r requirements.txt   # ④ 라이브러리 설치
COPY ./app ./app               # ⑤ 그 다음에 소스코드 복사
EXPOSE 8000                    # ⑥ 8000 포트 쓴다고 문서화
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]  # ⑦ 실행
```

**왜 ③ requirements 를 ⑤ 코드보다 먼저 복사할까?** (레이어 캐싱)

도커는 Dockerfile을 **위→아래** 순서로 레이어를 쌓고, 바뀐 줄부터 다시 만듭니다.
- 내 **코드만** 고치면 → ⑤부터 다시. **④ pip install 은 캐시 재사용** → 빌드가 빠름.
- 만약 코드를 위에 복사했다면? 코드 한 글자만 고쳐도 매번 라이브러리를 새로 깔아 느려짐.
- 그래서 **자주 안 바뀌는 것(라이브러리)을 위에, 자주 바뀌는 것(내 코드)을 아래에** 둡니다.

### 2-2. 이미지 빌드

> ⚠️ 이 단계는 DB 없이 앱만 굽는 연습입니다. (DB 연결은 3단계에서!)

```bash
docker build -t guestbook:1.0 .
```

| 조각 | 뜻 |
|---|---|
| `build` | Dockerfile을 읽어 이미지를 만들라 |
| `-t guestbook:1.0` | 이미지에 `이름:태그` 붙이기 |
| `.` | Dockerfile이 있는 위치(현재 폴더) |

처음엔 라이브러리를 받느라 조금 걸립니다. 마지막에 `naming to ...guestbook:1.0`
또는 `Successfully tagged guestbook:1.0` 같은 줄이 나오면 성공입니다.
(도커 버전에 따라 문구는 조금 다를 수 있어요.)

빌드된 이미지 확인:

```bash
docker images
```

목록에서 `guestbook` `1.0` 이 보이면 됩니다.

> 💡 여기서 **"코드만 고친 뒤 다시 빌드"** 를 해보면 캐시 효과를 체감할 수 있어요.
> `app/main.py` 를 살짝 고치고 다시 `docker build` → `CACHED` 라고 표시되는 레이어가 보입니다.

> ℹ️ 이 단계에서 만든 이미지를 `docker run` 으로 단독 실행하면 DB가 없어 시작 중
> "DB 대기 중..." 로그가 반복됩니다. 정상입니다 — DB는 **3단계**에서 붙입니다.
> 확인만 했으면 다음으로 넘어가세요.

> ✅ **2단계에서 배운 것**: `Dockerfile` 로 내 코드를 이미지로 만든다.
> 줄 순서 = 레이어 순서 = 빌드 속도. 의존성을 위에 두면 캐시가 살아난다.

---

## 3단계 · Compose로 앱 + DB 함께 띄우기

> 🎯 **목표**: 방명록 앱(backend) + PostgreSQL(db)을 **한 명령**으로 실행.
> **개념**: `docker-compose.yml`, `depends_on`, 컨테이너끼리 **이름으로 통신**, `.env`.

실제 서비스는 앱 하나로 안 끝나죠. 앱 + DB처럼 컨테이너 여러 개가 함께 돕니다.
이걸 파일 하나로 정의하고 한 방에 띄우는 게 **Docker Compose**입니다.

### 3-1. 환경변수 파일 만들기 (.env)

비밀번호를 코드에 박지 않기 위해, 템플릿을 복사해 `.env` 를 만듭니다.

**macOS / Linux**
```bash
cp .env.example .env
```

**Windows (CMD)**
```bat
copy .env.example .env
```

> 명령이 헷갈리면, 그냥 파일 탐색기에서 `.env.example` 을 복사해 이름을 `.env` 로 바꿔도 됩니다.

[`.env`](.env.example) 안에는 DB 접속 정보가 들어 있습니다:

```bash
POSTGRES_USER=guest
POSTGRES_PASSWORD=guest1234
POSTGRES_DB=guestbook
```

> 🔒 **보안 1순위**: `.env` 는 `.gitignore` 에 등록돼 있어 깃에 안 올라갑니다.
> "분리(.env로 빼기)"와 "깃 제외" **둘 다** 해야 진짜 분리예요.

### 3-2. compose 파일 구조 이해하기

[`docker-compose.yml`](docker-compose.yml)의 핵심 골격입니다:

```yaml
services:
  db:                                  # ← 컨테이너 1: 데이터베이스
    image: postgres:16                 #   공식 이미지 가져다 쓰기
    environment: [POSTGRES_USER, ...]  #   .env 값 주입
    ports: ["5433:5432"]               #   호스트 5433 (로컬 DB와 충돌 회피)
    volumes: [db_data:/var/lib/postgresql/data]  # 데이터 영속성
    healthcheck: pg_isready ...        #   "DB 준비 완료" 판정 기준

  backend:                             # ← 컨테이너 2: 우리 앱
    build: .                           #   Dockerfile로 직접 빌드
    ports: ["8000:8000"]
    environment:
      DATABASE_URL: ...@db:5432/...    #   ★ 호스트가 'db' — 서비스 이름으로 통신!
    depends_on:
      db:
        condition: service_healthy     #   ★ db가 healthy 될 때까지 기다렸다 시작
```

**꼭 짚을 포인트 2가지:**

1. **컨테이너끼리는 IP 말고 '이름'으로 통신.**
   `DATABASE_URL` 의 호스트가 `localhost` 가 아니라 `db` 입니다.
   같은 compose 네트워크에 묶이면 **서비스 이름(`db`)** 으로 바로 서로를 찾습니다.
   > 🏢 아파트 비유: "지금 내 위치 좌표로 와"(IP)가 아니라 "그냥 철수네 집으로 배달해줘"(이름).
   > 컨테이너는 재시작하면 IP가 바뀌지만, 이름은 안 바뀌니까요.

2. **`depends_on` 함정 피하기.**
   `depends_on` 을 **리스트(`- db`)** 로 쓰면 "db를 먼저 *시작*"까지만 보장하고,
   DB가 안에서 **접속 받을 준비가 됐는지는 안 기다립니다.** → 앱이 먼저 떠서
   `connection refused` 로 죽을 수 있어요.
   그래서 여기선 **객체 형태(서비스 이름 아래에 옵션을 다는 형태) + `condition: service_healthy`** 로 바꿔,
   db의 `healthcheck` 가 통과할 때까지 기다렸다 backend를 시작합니다.

### 3-3. 실행!

```bash
docker compose up --build
```

- `up` : compose 파일대로 컨테이너 생성 + 시작
- `--build` : 시작 전에 이미지를 새로 빌드 (Dockerfile/코드 바뀌었을 때 필수)

로그가 주르륵 나오다가, 이런 흐름이 보이면 성공입니다:

```
guestbook-db       | ... database system is ready to accept connections
guestbook-backend  | [startup] DB 연결 성공 (시도 1회) · 테이블 준비 완료
guestbook-backend  | INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 3-4. 확인

브라우저에서 **http://localhost:8000** → 방명록 화면! 이름과 한 마디를 남겨보세요.

**http://localhost:8000/docs** 로 들어가면 API 문서가 있습니다.
FastAPI가 코드(라우트·스키마)를 읽어 **Swagger UI 문서를 자동으로 만들어** 주기 때문이에요.
여기서 `POST /messages` 를 직접 눌러 테스트할 수도 있어요.

터미널(새 창)에서 `curl` 로도 테스트 가능:

```bash
# 방명록 작성
curl -X POST http://localhost:8000/messages \
  -H "Content-Type: application/json" \
  -d '{"name":"유경","content":"도커 재밌어요!"}'

# 방명록 목록 조회
curl http://localhost:8000/messages
```

### 3-5. 잠깐 멈추기

지금은 끄지 말고 4단계로 바로 가세요. (끄려면 실행한 터미널에서 `Ctrl+C`)

> ✅ **3단계에서 배운 것**: `docker compose up` 한 줄로 앱+DB를 함께 띄운다.
> 컨테이너끼리는 **서비스 이름**으로 통신하고, `depends_on ... condition` 으로 순서를 잡는다.

---

## 4단계 · 볼륨 + Hot Reload

> 🎯 **목표 A**: 컨테이너를 지워도 방명록이 살아남는지 확인 (데이터 영속성).
> 🎯 **목표 B**: 코드를 고치면 서버가 자동으로 반영하는지 확인 (Hot Reload).

### 4-A. 볼륨 = 데이터 영속성 (직접 실험!)

컨테이너는 **일회용**입니다. 컨테이너 안에 저장한 데이터는 컨테이너를 지우면 사라져요.
그래서 **지워지면 안 되는 데이터(회원·게시물 등)는 바깥(볼륨)에 저장**합니다.

우리 compose에는 이미 볼륨이 걸려 있습니다:

```yaml
db:
  volumes:
    - db_data:/var/lib/postgresql/data   # DB 데이터를 볼륨에 저장
```

**실험해 봅시다.**

1. 3단계에서 방명록을 몇 개 남겼는지 확인 (http://localhost:8000).
2. 컨테이너를 **완전히 내립니다** (하지만 볼륨은 남김):
   ```bash
   docker compose down
   ```
   > `down` = 컨테이너 종료 + 삭제. 하지만 **이름 있는 볼륨 `db_data` 는 안 지웁니다.**
3. 다시 띄웁니다:
   ```bash
   docker compose up --build
   ```
4. 브라우저 새로고침 → **아까 남긴 방명록이 그대로 있습니다!** 🎉
   컨테이너는 새로 태어났지만, 데이터는 볼륨(집 밖 창고)에 남아있었던 거죠.

**이번엔 볼륨까지 지워봅니다:**

```bash
docker compose down -v      # -v = 볼륨(데이터)까지 삭제
docker compose up --build
```

→ 이번엔 방명록이 **싹 비워졌습니다.** 볼륨을 지웠으니까요.

> 🏢 아파트 비유: 볼륨 = 집 밖 개인 창고. 집(컨테이너)을 철거해도 창고 짐(데이터)은 남는다.
> `-v` 는 창고까지 비우는 것.

### 4-B. Hot Reload = 코드 고치면 자동 반영

매번 이미지를 다시 빌드하지 않고도, 코드를 고치면 즉시 반영되게 하는 기능입니다.
compose의 `backend` 에 이미 두 가지가 세팅돼 있어요:

```yaml
backend:
  volumes:
    - ./app:/app/app          # ① 내 PC의 app 폴더를 컨테이너와 연결(바인드 마운트)
  command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload   # ② --reload
```

- ① **바인드 마운트**: 내 PC에서 파일을 고치면 컨테이너 안 파일도 즉시 바뀜.
- ② **`--reload`**: uvicorn이 파일 변경을 감지하면 서버를 자동 재시작.

**실험해 봅시다.**

1. compose가 떠 있는 상태에서(`docker compose up`), `app/main.py` 를 엽니다.
2. `index()` 함수 안의 제목을 바꿔봅니다. 예:
   ```python
   <h1>🐳 도커 방명록</h1>
   ```
   ↓
   ```python
   <h1>🐳 도커 방명록 (수정됨!)</h1>
   ```
3. 저장하는 순간, 터미널 로그에 이런 게 뜹니다:
   ```
   WARNING:  WatchFiles detected changes in 'app/main.py'. Reloading...
   ```
4. 브라우저 새로고침 → 제목이 바뀌어 있습니다. **다시 빌드 안 했는데도!** 🎉

> ✅ **4단계에서 배운 것**: 볼륨은 데이터를 컨테이너 밖에 남겨 영속성을 준다.
> 소스 폴더를 바인드 마운트 + `--reload` 하면 코드 수정이 즉시 반영된다.

---

## 5단계 · Docker Compose Watch (심화)

> 🎯 **목표**: 바인드 마운트보다 더 똑똑한 `watch` 모드를 써본다. (Compose v2.22+)

4단계의 바인드 마운트는 잘 되지만, **의존성(requirements.txt)이 바뀌면** 수동으로 다시
빌드해야 합니다. `watch` 는 이걸 **상황에 맞게 자동 처리**해 줍니다.

compose에 이미 규칙이 들어 있어요:

```yaml
backend:
  develop:
    watch:
      - action: sync              # 코드가 바뀌면 → 컨테이너로 즉시 복사(재빌드 X)
        path: ./app
        target: /app/app
        ignore: [__pycache__/]
      - action: rebuild           # requirements.txt가 바뀌면 → 이미지 자동 재빌드
        path: ./requirements.txt
```

| action | 언제 | 무엇을 |
|---|---|---|
| `sync` | 소스코드 변경 | 컨테이너로 파일만 동기화 (빠름) |
| `rebuild` | 의존성 변경 | 이미지를 통째로 다시 빌드 |

**실행:**

```bash
# 기존 것 내리고
docker compose down

# watch 모드로 시작
docker compose up --build --watch
```

이제 `app/` 안의 코드를 고치면 → 자동 `sync`,
`requirements.txt` 를 고치면 → 자동 `rebuild` 가 도는 걸 로그로 볼 수 있습니다.

> ✅ **5단계에서 배운 것**: `watch` 는 변경 종류(코드/의존성)에 따라
> `sync` 또는 `rebuild` 를 자동으로 골라 실행한다.

---

## 🧹 실습 마무리 · 정리하기

실습이 끝나면 리소스를 정리합니다.

```bash
# 컨테이너 종료 + 삭제 (데이터는 남김)
docker compose down

# 데이터(볼륨)까지 싹 지우기
docker compose down -v

# 안 쓰는 이미지·컨테이너 정리 (디스크 확보)
docker system prune
```

---

## 🚀 전체 흐름 한눈에 (치트시트)

```bash
# 1단계 — 남의 이미지 실행
docker pull nginx:latest
docker run -d -p 8080:80 --name my-nginx nginx:latest
docker stop my-nginx && docker rm my-nginx

# 2단계 — 내 앱 이미지 빌드
docker build -t guestbook:1.0 .

# 3단계 — 앱 + DB 함께 실행
cp .env.example .env                  # Windows(CMD): copy .env.example .env
docker compose up --build            # http://localhost:8000

# 4단계 — 볼륨/핫리로드 실험
docker compose down                  # 데이터 유지
docker compose up --build
docker compose down -v               # 데이터 삭제

# 5단계 — watch 모드
docker compose up --build --watch

# 정리
docker compose down -v
docker system prune
```

---

## 🆘 에러가 나나요?

포트 충돌(`port is already allocated`), 로컬 DB와의 충돌, 캐시 문제 등
자주 겪는 에러와 해결법은 [`docs/TROUBLESHOOTING.md`](docs/TROUBLESHOOTING.md) 에 정리해 뒀습니다.

---

## 📖 더 읽기

- [`docs/CONCEPTS.md`](docs/CONCEPTS.md) — 도커를 왜 쓰는가, VM vs 컨테이너, 아파트 비유 총정리
- [Docker 공식 문서](https://docs.docker.com/) · [Compose 문서](https://docs.docker.com/compose/) · [Compose Watch](https://docs.docker.com/compose/file-watch/)

---

**수고하셨습니다! 🎉** 이제 도커의 핵심 흐름 — `이미지 → 컨테이너 → Compose → 볼륨/네트워크` — 이 손에 익었습니다.
