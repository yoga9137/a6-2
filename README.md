# 🚀 글을 쓰고·보고·고치고·지울 수 있는 게시판형 웹 서비스 만들기: 메모 앱

## 🗂️ 미션 소개

FastAPI, SQLAlchemy, Jinja2로 만든 메모 웹 앱이다. 요청이 **라우터 → 서비스 → 저장소 → DB**를 거쳐 화면으로 돌아오는 흐름을 역할별로 나눠 구현했다.

## 📌 진행 상태

필수 기능과 보너스(검색, 검증, 화면 이동)를 구현했고 자동 점검을 통과한다.

## 🗂️ 실행 방법

Python 3.10 이상.

```bash
python -m venv .venv
source .venv/bin/activate              # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload          # http://localhost:8000
```

자동 점검: `python tests/smoke_test.py` (임시 DB를 쓰므로 내 메모는 바뀌지 않는다)

저장된 데이터 확인: 처음 실행하면 `database.db`가 생긴다. DB Browser for SQLite로 열거나 아래 명령을 쓴다.

```bash
python -c "import sqlite3; print(*sqlite3.connect('database.db').execute('SELECT * FROM memos'), sep='\n')"
```

## 🗂️ 경로

| 메서드 | 경로 | 동작 | 응답 |
| --- | --- | --- | --- |
| GET | `/` | 홈 | 화면 |
| GET | `/memos?q=` | 목록, 제목 검색 | 화면 |
| GET | `/memos/new` | 등록 폼 | 화면 |
| POST | `/memos` | 등록 | 303 → 상세 |
| GET | `/memos/{id}` | 상세 | 화면, 없으면 404 안내 |
| GET | `/memos/{id}/edit` | 수정 폼 | 화면 |
| POST | `/memos/{id}` | 수정 | 303 → 상세 |
| POST | `/memos/{id}/delete` | 삭제 | 303 → 목록 |

## 🗂️ 폴더 구조

```text
a6-2
├── app/
│   ├── main.py           # 앱 조립, 공통 오류 화면
│   ├── database.py       # DB 연결, 요청별 세션
│   ├── routers/          # 요청과 응답
│   ├── services/         # 업무 규칙
│   ├── repositories/     # DB 접근
│   ├── models/           # ORM 모델(Memo)
│   ├── schemas/          # 입력 검증, 화면용 값
│   ├── templates/        # Jinja2 화면
│   └── static/style.css
├── tests/smoke_test.py
└── requirements.txt
```

## 🗂️ 평가 때 설명할 내용

**Q. 요청은 어떻게 흐르는가?**

메모 등록이라면 `routers/memos.py`가 폼 값을 받아 검증하고, `MemoService.create`에 맡긴다. 서비스는 `Memo` 객체를 만들고 `MemoRepository.save`가 DB에 저장한다. 라우터는 상세 주소로 리다이렉트하고, 그 GET 요청이 템플릿을 그린다.

**Q. GET과 POST를 왜 나누는가?**

GET은 조회라 여러 번 해도 데이터가 바뀌지 않아야 한다. 브라우저와 검색 로봇이 링크를 미리 열 수 있기 때문이다. 데이터를 바꾸는 일은 POST로 한다. 그래서 삭제도 링크가 아니라 폼 버튼이다.

**Q. 폼 값은 어떻게 서버에 전달되는가?**

입력칸의 `name`이 키가 되어 본문으로 전송되고 FastAPI의 `Form()`이 같은 이름의 매개변수에 넣는다. 이어서 Pydantic 모델 `MemoInput`이 빈 값과 길이를 검사한다.

**Q. PRG 패턴을 쓰는 이유는?**

POST 결과를 바로 화면으로 주면 새로고침할 때 같은 글이 또 등록된다. 303으로 다른 주소를 GET하게 하면 새로고침해도 조회만 반복된다.

**Q. ORM은 어떻게 CRUD를 하는가?**

`Memo` 클래스가 `memos` 표에, 객체 하나가 행 하나에 대응한다. `session.add`는 INSERT, 객체의 값을 바꾸면 UPDATE, `session.delete`는 DELETE가 되고 `commit`할 때 확정된다. 세션은 `Depends(get_db)`로 요청마다 새로 받고 끝나면 닫는다.

## 🗂️ AI 활용

코드, 스크립트, 문서의 초안을 AI(Claude)로 작성했다. 제출 전에 직접 실행하고 이해한 내용으로 고친다.

## 🗂️ IT 전문 용어 정리

이 미션에 나오는 용어를 처음 보는 사람도 이해할 수 있게 풀어 썼다.

| 용어 | 설명 |
| --- | --- |
| FastAPI | 파이썬으로 웹 서버와 API를 만드는 도구(프레임워크)다. |
| Uvicorn | FastAPI로 만든 앱을 실제로 실행해 요청을 받아 주는 서버 프로그램이다. |
| SSR | Server Side Rendering. 서버가 완성된 화면을 만들어 브라우저에 보내는 방식이다. |
| 템플릿(Jinja2) | 빈칸이 있는 HTML 틀이다. 서버가 데이터를 채워 화면을 완성한다. |
| CRUD | Create(등록), Read(조회), Update(수정), Delete(삭제)의 앞 글자다. 데이터를 다루는 기본 네 가지 동작을 뜻한다. |
| GET / POST | GET은 조회 요청, POST는 데이터를 보내 무언가를 바꾸는 요청이다. |
| 라우터 / 서비스 / 저장소 | 역할을 나눈 세 층이다. 라우터는 요청과 응답, 서비스는 업무 규칙, 저장소는 데이터베이스 접근을 맡는다. |
| ORM(SQLAlchemy) | SQL을 직접 쓰지 않고 파이썬 객체로 데이터베이스를 다루게 해 주는 도구다. |
| SQLite | 파일 하나로 동작하는 가벼운 데이터베이스다. 서버를 따로 설치하지 않아도 된다. |
| 의존성 주입(Depends) | 함수에 필요한 것을 직접 만들지 않고 밖에서 넣어 주는 방식이다. FastAPI에서는 `Depends`를 쓴다. |
| PRG 패턴 | Post-Redirect-Get. 저장 후 다른 주소로 이동시켜, 새로고침해도 같은 내용이 또 저장되지 않게 한다. |
| 리다이렉트 | 브라우저에게 다른 주소로 가라고 알려 주는 응답이다. 303은 GET으로 이동하라는 뜻이다. |
| 검증(Validation) | 입력값이 규칙에 맞는지 확인하는 일이다. 화면에서 막더라도 서버에서 반드시 다시 확인한다. |
