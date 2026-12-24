"""서버를 임시 DB로 띄우고 표준 라이브러리로 전체 흐름을 확인한다.

실행: python tests/smoke_test.py  (추가 패키지가 필요 없다)
"""
import http.client
import os
import re
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.parse import quote, urlencode

ROOT = Path(__file__).resolve().parent.parent


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def request(method, path, form=None):
    connection = http.client.HTTPConnection("127.0.0.1", PORT, timeout=5)
    headers = {"Content-Type": "application/x-www-form-urlencoded"} if form is not None else {}
    connection.request(method, path, urlencode(form) if form is not None else None, headers)
    response = connection.getresponse()
    return response.status, response.getheader("location"), response.read().decode()


def check(name, condition):
    print(("통과" if condition else "실패"), name)
    if not condition:
        sys.exit(1)


PORT = free_port()
with tempfile.TemporaryDirectory() as folder:
    db = Path(folder) / "test.db"
    server = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(PORT), "--log-level", "warning"],
                              cwd=ROOT, env={**os.environ, "MEMO_DB": str(db)})
    try:
        for _ in range(100):
            try:
                request("GET", "/")
                break
            except OSError:
                time.sleep(0.1)
        status, _, body = request("GET", "/")
        check("홈에 목록과 등록 링크가 있다", status == 200 and 'href="/memos"' in body and 'href="/memos/new"' in body)
        check("빈 목록 안내", "아직 메모가 없습니다" in request("GET", "/memos")[2])

        status, location, _ = request("POST", "/memos", {"title": "첫 메모", "content": "<script>x</script>"})
        check("등록 후 303으로 상세 이동", status == 303 and re.fullmatch(r"/memos/\d+", location))
        body = request("GET", location)[2]
        check("상세에 전체 필드, 스크립트는 글자로 표시", "첫 메모" in body and "&lt;script&gt;" in body and "작성" in body)

        status, _, body = request("POST", "/memos", {"title": "   ", "content": "남아야 하는 내용"})
        check("빈 제목은 저장하지 않고 입력을 유지", status == 422 and "제목을 입력하세요" in body and "남아야 하는 내용" in body)
        check("101자 제목 거부", "100자 이내" in request("POST", "/memos", {"title": "가" * 101, "content": "x"})[2])

        check("수정 폼에 기존 값", 'value="첫 메모"' in request("GET", location + "/edit")[2])
        status, moved, _ = request("POST", location, {"title": "바꾼 100% 메모", "content": "새 내용"})
        check("수정 후 303", status == 303 and moved == location and "바꾼" in request("GET", location)[2])

        request("POST", "/memos", {"title": "둘째", "content": "x"})
        body = request("GET", "/memos?q=" + quote("%"))[2]
        check("검색어의 %를 글자로 취급", "바꾼 100%" in body and "둘째" not in body)
        with sqlite3.connect(db) as connection:
            check("SQLite 파일에 저장됨", connection.execute("SELECT COUNT(*) FROM memos").fetchone()[0] == 2)

        status, moved, _ = request("POST", location + "/delete", {})
        check("삭제 후 303으로 목록 이동", status == 303 and moved == "/memos")
        for path in (location, location + "/edit", "/memos/abc"):
            status, _, body = request("GET", path)
            check(f"없는 데이터 안내 {path}", status == 404 and "해당 데이터를 찾을 수 없습니다" in body)
        check("없는 메모 삭제도 안내", request("POST", location + "/delete", {})[0] == 404)
    finally:
        server.terminate()
        server.wait()
print("모든 확인을 통과했다.")
