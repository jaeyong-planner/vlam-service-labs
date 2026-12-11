#!/usr/bin/env python3
"""『VLAM 서비스 구축』 제14장. 스마트글래스 SQLite WAL + BEGIN IMMEDIATE 원자적 동의 소비"""

import json, sqlite3, sys, tempfile
from pathlib import Path
if "__file__" in globals():
    sys.path.insert(0, str(Path(__file__).parent))
from vlam_fixtures import ensure_fixtures

events = [json.loads(ln) for ln in ensure_fixtures()["ch14"].read_text(encoding="utf-8").splitlines() if ln.strip()]
with tempfile.TemporaryDirectory() as tmpd:
    conn = sqlite3.connect(f"{tmpd}/smartglasses.db", isolation_level=None)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("CREATE TABLE events (event_id TEXT PRIMARY KEY, cue TEXT, event_time REAL, available_at REAL);")
    conn.execute("CREATE TABLE approvals (token_id TEXT PRIMARY KEY, consumed INTEGER DEFAULT 0);")
    conn.executemany("INSERT INTO events VALUES (?, ?, ?, ?);", [(e["event_id"], e["cue"], e["event_time"], e["available_at"]) for e in events])
    conn.execute("INSERT INTO approvals VALUES ('tok_cup_01', 0);")

    pit_rows = [r[0] for r in conn.execute("SELECT event_id FROM events WHERE event_time <= 102.0 AND available_at <= 102.0;").fetchall()]
    def consume_once(tid: str) -> bool:
        conn.execute("BEGIN IMMEDIATE;")
        cur = conn.execute("UPDATE approvals SET consumed=1 WHERE token_id=? AND consumed=0;", (tid,))
        conn.execute("COMMIT;")
        return cur.rowcount == 1
    first_try, second_try = consume_once("tok_cup_01"), consume_once("tok_cup_01")
    print(f"[CH14 픽스처+SQLite WAL 검증] PIT 정합 이벤트={pit_rows} (미래 누수 0건) | 1차 토큰 소비={first_try}, 2차 중복 소비 차단={not second_try}")
