# backapp

FastAPI + PostgreSQL 16 백엔드. 이메일 회원가입과 JWT 로그인(access / refresh token)을 제공한다.

## 목차

- [기술 스택](#기술-스택)
- [사전 준비](#사전-준비)
- [빠른 시작](#빠른-시작)
- [환경변수](#환경변수)
- [실행 방법](#실행-방법)
- [API](#api)
- [인증 방식](#인증-방식)
- [DB](#db)
- [프로젝트 구조](#프로젝트-구조)
- [문제 해결](#문제-해결)

## 기술 스택

| 구분 | 사용 |
|---|---|
| 언어 | Python 3.12 |
| 웹 | FastAPI, Uvicorn |
| DB | PostgreSQL 16, SQLAlchemy 2 (async), asyncpg |
| 설정·검증 | Pydantic 2, pydantic-settings |
| 인증 | PyJWT, bcrypt |
| 실행 환경 | Conda, Docker Compose |

## 사전 준비

- Git
- [Docker Desktop](https://www.docker.com/products/docker-desktop/): PostgreSQL 실행에 필요하다.
- Conda (Miniforge 또는 Anaconda): API를 로컬에서 실행할 때만 필요하다.

`environment.yaml`에는 PyTorch(CUDA 12.4) 등 용량이 큰 패키지가 있어 환경 생성과 이미지 빌드에 시간이 걸린다.

## 빠른 시작

저장소 루트에서 실행한다.

```bash
git clone https://github.com/kdt-jiho/f_backapp.git
cd f_backapp
cp .env.example .env
```

`.env`의 `POSTGRES_PASSWORD`와 `JWT_SECRET_KEY`를 채운 뒤 Docker Desktop을 켜고 실행한다.

```bash
docker compose up -d --build
curl http://localhost:8000/health
```

`{"status":"ok"}`가 나오면 정상이다. API 문서는 http://localhost:8000/docs 에서 본다.

## 환경변수

`.env.example`을 `.env`로 복사해서 쓴다. `.env`는 커밋하지 않는다.

`JWT_SECRET_KEY`는 아래 명령으로 만든다.

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

| 변수 | 필수 | 기본값 | 설명 |
|---|---|---|---|
| `POSTGRES_HOST` | O | - | DB 호스트. Docker의 api 컨테이너에서는 `postgres`로 덮어쓴다 |
| `POSTGRES_PORT` | | `5432` | 호스트에 노출되는 DB 포트. `.env.example`에는 `5433`으로 되어 있다 |
| `POSTGRES_USER` | O | - | DB 사용자 |
| `POSTGRES_PASSWORD` | O | - | DB 비밀번호 |
| `POSTGRES_DB` | O | - | DB 이름 |
| `JWT_SECRET_KEY` | O | - | JWT 서명 키 (32자 이상) |
| `JWT_ALGORITHM` | | `HS256` | `HS256` / `HS384` / `HS512` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | | `30` | access token 만료(분) |
| `REFRESH_TOKEN_EXPIRE_DAYS` | | `14` | refresh token 만료(일) |
| `CORS_ORIGINS` | O | - | 허용 origin, 쉼표로 구분 |

필수값이 없거나 비어 있으면 앱이 기동하지 않는다. DB 접속 정보는 URL 한 줄로 합치지 않고 위 변수로 나눠 적는다.

## 실행 방법

모든 명령은 저장소 루트에서 실행한다. 루트에서 실행해야 `.env`를 읽는다.

### 방법 1: 전부 Docker

API와 DB를 모두 컨테이너로 띄운다. `src/`를 고치면 API가 자동으로 다시 시작한다.

```bash
docker compose up -d --build      # 시작
docker compose logs -f api        # 로그 보기
docker compose down               # 종료 (DB 데이터는 유지)
```

주소는 http://localhost:8000 이다. Compose 프로젝트 이름은 `test`다.

### 방법 2: DB만 Docker, API는 Conda

```bash
docker compose up -d postgres
conda env create -f environment.yaml   # 처음 한 번만
conda activate f_backapp
uvicorn main:app --app-dir src --reload --port 10000
```

주소는 http://localhost:10000 이다. `--port`를 빼면 8000번을 쓴다.

이미 만든 환경에 `environment.yaml` 변경을 반영하려면 다음을 실행한다.

```bash
conda env update -f environment.yaml
```

### Windows 실행 스크립트

`f_backapp` 환경을 만들고 DB를 켠 상태라면, 환경을 활성화하지 않고 아래 한 줄로 API를 10000번 포트에 띄울 수 있다.

```powershell
.\.claude\run.cmd
```

이 스크립트는 API만 실행한다. Docker Desktop과 DB는 켜주지 않는다.

## API

| 메서드 | 경로 | 요청 | 성공 응답 | 주요 오류 |
|---|---|---|---|---|
| GET | `/health` | - | `200` 상태 | - |
| POST | `/auth/signup` | JSON: `email`, `password` | `201` 사용자 정보 | `409` 중복 이메일, `422` 입력값 오류 |
| POST | `/auth/login` | 폼: `username`(이메일), `password` | `200` 토큰 | `401` 계정 정보 불일치 |
| POST | `/auth/refresh` | JSON: `refresh_token` | `200` 새 토큰 | `401` 만료·잘못된 토큰 |

### 예시

아래는 Bash 기준이다. Windows PowerShell에서는 `/docs` 화면에서 실행하는 편이 편하다. 방법 2로 실행했다면 포트를 `10000`으로 바꾼다.

```bash
# 회원가입
curl -X POST http://localhost:8000/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password123"}'

# 로그인
curl -X POST http://localhost:8000/auth/login \
  -d "username=user@example.com" -d "password=password123"

# 토큰 재발급
curl -X POST http://localhost:8000/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{"refresh_token": "<refresh_token>"}'
```

회원가입 응답:

```json
{
  "id": 1,
  "email": "user@example.com",
  "is_active": true,
  "created_at": "2027-01-01T00:00:00Z"
}
```

로그인·재발급 응답:

```json
{
  "access_token": "...",
  "refresh_token": "...",
  "token_type": "bearer"
}
```

## 인증 방식

- 비밀번호는 bcrypt로 해시해 저장한다. 8자 이상, UTF-8 기준 72바이트 이하여야 한다.
- 이메일은 소문자로 바꿔 저장하고 비교한다.
- 토큰은 access와 refresh를 구분한다. 한쪽을 다른 용도로 쓰면 `401`이 난다.
- 재발급해도 이전 refresh token은 만료 전까지 유효하다. 서버에 저장하지 않아 강제 로그아웃은 아직 지원하지 않는다.

로그인이 필요한 API는 `CurrentUser` 의존성을 받고, 클라이언트는 `Authorization: Bearer <access_token>` 헤더를 보낸다.

```python
from app.dependency.auth import CurrentUser
from app.schema.user import UserRead


@router.get("/me", response_model=UserRead)
async def me(user: CurrentUser):
    return user
```

위 `/me`는 사용 예시이며 아직 구현된 API는 아니다.

## DB

### 접속 (DBeaver · VS Code)

컨테이너를 띄운 뒤 아래 정보로 접속한다. 값은 `.env.example` 기준이다.

| 항목 | 값 |
|---|---|
| Host | `localhost` |
| Port | `5433` |
| Database | `test` |
| Username | `test` |
| Password | `.env`의 `POSTGRES_PASSWORD` |

- DBeaver: 프로젝트를 만들고 **Set Active Project**로 지정한 뒤 PostgreSQL 연결을 추가한다.
- VS Code: PostgreSQL 확장을 설치하고 연결을 추가한다. `test` DB → `public` 스키마 → `users` 테이블 순서로 펼친다.

VS Code나 DBeaver는 DB를 켜주지 않는다. 컨테이너가 실행 중이어야 한다.

### users 테이블

| 컬럼 | 타입 | 설명 |
|---|---|---|
| `id` | `BIGINT` | 기본 키, 자동 증가 |
| `email` | `VARCHAR(320)` | 고유값 |
| `hashed_password` | `VARCHAR(255)` | bcrypt 해시 |
| `is_active` | `BOOLEAN` | 기본값 `TRUE` |
| `created_at` | `TIMESTAMPTZ` | 기본값 `now()` |

### 마이그레이션

`migrations/`의 SQL은 DB 볼륨이 비어 있는 첫 기동 때 자동 적용된다. 이미 만들어진 DB에는 직접 적용한다.

```bash
docker compose exec postgres sh -c 'psql -v ON_ERROR_STOP=1 -U $POSTGRES_USER -d $POSTGRES_DB -f /docker-entrypoint-initdb.d/001_init.sql'
```

### DB 초기화

DB 이름·사용자·비밀번호는 볼륨을 처음 만들 때 정해진다. `.env`에서 이 값을 바꿨다면 볼륨을 지우고 다시 만들어야 한다. **DB 데이터가 모두 삭제된다.**

```bash
docker compose down -v
docker compose up -d
```

## 프로젝트 구조

```
.
├─ src/
│  ├─ main.py              # 앱 생성, CORS, 라우터 등록
│  └─ app/
│     ├─ api/              # 라우터 (health, auth)
│     ├─ config/           # 환경변수 설정
│     ├─ dependency/       # DB 세션, 현재 사용자
│     ├─ infrastructure/   # DB 엔진
│     ├─ model/            # SQLAlchemy 모델
│     ├─ schema/           # 요청·응답 스키마
│     └─ util/             # JWT, 비밀번호 해시
├─ migrations/             # SQL 마이그레이션
├─ .env.example
├─ environment.yaml        # Conda 환경
├─ Dockerfile
└─ docker-compose.yml
```

## 문제 해결

| 증상 | 확인할 것 |
|---|---|
| `failed to connect to the docker API` | Docker Desktop이 켜져 있는지 확인한다 |
| 기동 시 `ValidationError` | `.env`가 루트에 있고 필수값이 채워져 있는지 확인한다 |
| `uvicorn` 실행 시 모듈을 찾지 못함 | `conda activate f_backapp`을 했는지 확인한다 |
| 회원가입·로그인만 `500` | DB 컨테이너가 켜져 있는지, 포트가 `5433`인지 확인한다 |
| `password authentication failed` | 볼륨을 만든 뒤 `.env`의 계정 정보를 바꿨는지 확인한다 ([DB 초기화](#db-초기화)) |
| `port is already allocated` | 방법 1과 2를 동시에 실행했거나 다른 프로그램이 포트를 쓰는지 확인한다 |
