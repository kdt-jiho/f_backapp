# backapp

FastAPI + PostgreSQL 16 백엔드.

## 환경변수

`.env.example`을 `.env`로 복사한 뒤 `POSTGRES_PASSWORD`와 `JWT_SECRET_KEY`를 채운다. `.env`는 커밋하지 않는다.

```bash
cp .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"   # JWT_SECRET_KEY 생성
```

| 변수 | 필수 | 기본값 | 설명 |
|---|---|---|---|
| `POSTGRES_HOST` | O | - | DB 호스트. Docker의 api 컨테이너에서는 `postgres`로 덮어쓴다 |
| `POSTGRES_PORT` | | `5433` | DB 포트 (호스트에 노출되는 포트). `.env.example` 기준이며, 변수를 아예 빼면 `5432`가 쓰인다 |
| `POSTGRES_USER` | O | - | DB 사용자 |
| `POSTGRES_PASSWORD` | O | - | DB 비밀번호 |
| `POSTGRES_DB` | O | - | DB 이름 |
| `JWT_SECRET_KEY` | O | - | JWT 서명 키 (32자 이상) |
| `JWT_ALGORITHM` | | `HS256` | `HS256` / `HS384` / `HS512` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | | `30` | access token 만료(분) |
| `REFRESH_TOKEN_EXPIRE_DAYS` | | `14` | refresh token 만료(일) |
| `CORS_ORIGINS` | O | - | 허용 origin, 쉼표로 구분 |

필수값이 없거나 비어 있으면 앱이 기동하지 않는다. DB 접속 정보는 URL 한 줄로 합치지 않고 위 변수로 나눠 적는다.

## 실행: Docker

```bash
docker compose up -d --build
curl http://localhost:8000/health
```

Compose 프로젝트 이름은 `test`다. API 문서는 http://localhost:8000/docs 에서 본다.

## 실행: Conda

DB는 컨테이너로 띄우고 API만 로컬에서 실행한다. 저장소 루트에서 실행해야 `.env`를 읽는다.

```bash
docker compose up -d postgres
conda env create -f environment.yaml
conda activate f_backapp
uvicorn main:app --app-dir src --reload
```

## DB 접속 (DBeaver · VS Code)

컨테이너를 띄운 뒤 아래 정보로 접속한다.

| 항목 | 값 |
|---|---|
| Host | `localhost` |
| Port | `5433` |
| Database | `test` |
| Username | `test` |
| Password | `.env`의 `POSTGRES_PASSWORD` |

- DBeaver: 프로젝트를 만들고 **Set Active Project**로 지정한 뒤 PostgreSQL 연결을 추가한다.
- VS Code: PostgreSQL 확장을 설치하고 연결을 추가한다. `users` 테이블은 `postgres`가 아니라 `test` DB에 있다.

DB 이름·사용자·비밀번호는 볼륨을 처음 만들 때 정해진다. `.env`에서 이 값을 바꿨다면 볼륨을 지우고 다시 만들어야 한다. **DB 데이터가 모두 삭제된다.**

```bash
docker compose down -v
docker compose up -d
```

## 마이그레이션

`migrations/`의 SQL은 DB 볼륨이 비어 있는 첫 기동 때 자동 적용된다. 이미 만들어진 DB에는 직접 적용한다.

```bash
docker compose exec postgres sh -c 'psql -v ON_ERROR_STOP=1 -U $POSTGRES_USER -d $POSTGRES_DB -f /docker-entrypoint-initdb.d/001_init.sql'
```

## API

| 메서드 | 경로 | 설명 |
|---|---|---|
| GET | `/health` | 상태 확인 |
| POST | `/auth/signup` | 회원가입 (JSON: `email`, `password`) |
| POST | `/auth/login` | 로그인 (폼: `username`에 이메일, `password`) |
| POST | `/auth/refresh` | 토큰 재발급 (JSON: `refresh_token`) |
