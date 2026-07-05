# 🆘 트러블슈팅 — 자주 나는 에러와 해결법

실습 중 막히면 여기서 증상으로 찾아보세요.

---

## 1. `Cannot connect to the Docker daemon`

**증상**: 아무 `docker` 명령이나 쳤는데 데몬에 연결할 수 없다고 나옴.

**원인**: Docker Desktop이 안 켜져 있음.

**해결**: Docker Desktop 앱을 실행하고, 메뉴바 고래 아이콘이 "running" 상태가 될 때까지 기다린 뒤 다시 시도.

---

## 2. `port is already allocated` / `address already in use`

**증상**: `docker compose up` 시 8000 또는 5433 포트가 이미 사용 중이라는 에러.

**원인**: 그 포트를 다른 프로세스(또는 이전에 안 끈 컨테이너)가 쓰고 있음.

**해결**:

먼저 안 끈 컨테이너가 있는지 확인하고 정리:

```bash
docker ps                 # 실행 중인 컨테이너 확인
docker compose down       # 이 프로젝트 컨테이너 정리
```

그래도 안 되면 포트를 누가 쓰는지 직접 확인:

**macOS / Linux**
```bash
lsof -i :8000             # 8000 포트 사용 프로세스 확인
kill -9 <PID>             # 해당 프로세스 종료
```

**Windows (PowerShell)**
```powershell
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

또는 `docker-compose.yml` 에서 **호스트 포트만** 바꾸기 (예: `8000:8000` → `8001:8000`),
이후 접속은 `http://localhost:8001`.

---

## 3. 로컬 PostgreSQL과 포트 충돌 (5432)

**증상**: `Bind for 0.0.0.0:5432 failed: port is already allocated`.

**원인**: 로컬에 PostgreSQL이 설치돼 자동 실행 중이라 5432가 겹침.

> 이 실습은 이미 **호스트 포트를 5433** 으로 빼놨기 때문에(`"5433:5432"`) 대부분 안 겹칩니다.
> 그래도 5433까지 겹친다면 아래로 해결하세요.

**방법 1 — 로컬 DB 잠깐 끄기 (권장)**

macOS:
```bash
brew services stop postgresql
brew services list           # 상태 확인
```

Linux:
```bash
sudo systemctl stop postgresql
```

Windows (관리자 PowerShell):
```powershell
Stop-Service postgresql-x64-16
```

**방법 2 — compose 호스트 포트 바꾸기**

```yaml
db:
  ports:
    - "5434:5432"   # 5433도 겹치면 5434로
```

> 컨테이너 내부끼리는 여전히 5432로 통신하므로 `DATABASE_URL` 은 안 바꿔도 됩니다.
> 바뀌는 건 "내 PC에서 DB에 직접 붙을 때"의 포트뿐입니다.

---

## 4. backend가 계속 `DB 대기 중...` 만 반복

**증상**: backend 로그에 `[startup] DB 대기 중... (시도 n/10)` 이 계속 뜸.

**원인 후보**:
- `.env` 를 안 만들었다 → `docker compose` 가 빈 값으로 뜸.
- `.env` 의 값과 `DATABASE_URL` 이 안 맞음.

**해결**:
```bash
cp .env.example .env         # .env 있는지 확인 (Windows CMD: copy .env.example .env)
docker compose down -v       # 깨끗이 내리고
docker compose up --build    # 다시
```

`down -v` 로 볼륨까지 지우면, 예전에 다른 비밀번호로 초기화된 DB 볼륨이 남아 생기는
인증 실패도 함께 해결됩니다.

---

## 5. 단독 `docker run` 했더니 DB 없어서 안 뜸

**증상**: 2단계에서 `docker build` 후 `docker run` 했더니 DB 연결 실패로 종료.

**원인**: 정상입니다. 2단계는 **앱만** 굽는 연습이라 DB가 없습니다.

**해결**: DB는 **3단계**에서 `docker compose up` 으로 함께 띄웁니다. 그쪽으로 진행하세요.

---

## 6. 코드를 고쳤는데 반영이 안 됨

**증상**: `app/` 파일을 고쳤는데 브라우저에 그대로.

**체크리스트**:
1. compose로 실행했나요? (`docker compose up`) — 단독 `docker run` 은 볼륨/reload가 없습니다.
2. 로그에 `WatchFiles detected changes ... Reloading` 이 뜨나요?
3. 브라우저 **강력 새로고침**(Cmd/Ctrl + Shift + R)으로 캐시를 비워보세요.
4. `requirements.txt`(의존성)를 바꿨다면 reload로는 부족 → `docker compose up --build` 로 재빌드.

---

## 7. 이미지 캐시가 꼬인 것 같을 때

**증상**: 분명히 고쳤는데 옛날 코드로 도는 느낌, 빌드가 이상함.

**해결**:
```bash
docker compose build --no-cache      # 캐시 없이 새로 빌드
docker builder prune                 # 빌드 캐시 정리
```

---

## 8. 디스크가 부족하다고 나옴

도커 이미지·볼륨이 쌓이면 용량을 많이 먹습니다.

```bash
docker system df           # 도커가 쓰는 용량 확인
docker system prune        # 안 쓰는 컨테이너/네트워크/이미지 정리
docker system prune -a --volumes   # (주의) 안 쓰는 볼륨까지 전부 정리
```

> ⚠️ `--volumes` 는 데이터까지 지웁니다. 중요한 볼륨이 없는지 확인 후 실행하세요.

---

## 그래도 안 되면

1. `docker compose logs -f` 로 전체 로그를 끝까지 읽어보세요. 대부분 원인이 로그에 있습니다.
2. `docker compose down -v && docker compose up --build` 로 **완전 초기화** 후 재시도.
3. 에러 메시지 전체를 복사해 검색하거나 멘토에게 공유하세요.
