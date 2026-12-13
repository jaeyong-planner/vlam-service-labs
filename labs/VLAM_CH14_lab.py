#!/usr/bin/env python3
"""『VLAM 서비스 구축』 제14장. 시점 정합, 동시 승인과 오프라인 복구."""

import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier


if __package__:
    from .vlam_fixtures import read_fixture
else:
    from vlam_fixtures import read_fixture


def consume_once(db, token, now, ready=None):
    """독립된 연결에서 유효한 승인을 한 번만 소비한다."""
    with closing(sqlite3.connect(db, isolation_level=None, timeout=5)) as conn:
        if ready is not None:
            ready.wait(timeout=5)
        conn.execute("BEGIN IMMEDIATE")
        with conn:
            changed = conn.execute(
                "UPDATE approvals SET consumed=1 "
                "WHERE token_id=? AND consumed=0 AND expires_at>?",
                (token, now),
            ).rowcount
        return changed == 1


def run_lab(offline_sec=45, token_ttl=60):
    if offline_sec < 0 or token_ttl <= 0:
        raise ValueError("단절 시간은 0 이상, 토큰 유효 시간은 양수여야 합니다.")
    events = [json.loads(line) for line in read_fixture("ch14").splitlines() if line.strip()]
    with TemporaryDirectory() as tmpd:
        db = Path(tmpd) / "smartglasses.db"
        # Windows에서는 임시 폴더를 정리하기 전에 모든 연결을 닫아야 한다.
        with closing(sqlite3.connect(db, isolation_level=None)) as conn:
            mode = conn.execute("PRAGMA journal_mode=WAL").fetchone()[0]
            if mode != "wal":
                raise RuntimeError("SQLite WAL 모드를 활성화할 수 없습니다.")
            conn.execute("CREATE TABLE events (event_id TEXT PRIMARY KEY, cue TEXT, "
                         "event_time REAL, available_at REAL)")
            conn.executemany(
                "INSERT INTO events VALUES (:event_id, :cue, :event_time, :available_at)", events
            )
            rows = conn.execute(
                "SELECT event_id FROM events WHERE event_time<=? AND available_at<=? "
                "ORDER BY event_time, event_id", (102.0, 102.0)
            ).fetchall()
            conn.execute("CREATE TABLE approvals (token_id TEXT PRIMARY KEY, "
                         "consumed INTEGER DEFAULT 0, expires_at REAL NOT NULL)")
            # 승인 발급 시각을 0초로 두고 재연결까지 흐른 시간을 비교한다.
            conn.execute("INSERT INTO approvals VALUES (?, 0, ?)", ("tok_cup_01", token_ttl))

        ready = Barrier(2)
        with ThreadPoolExecutor(max_workers=2) as workers:
            requests = [workers.submit(consume_once, db, "tok_cup_01", offline_sec, ready)
                        for _ in range(2)]
            successes = sum(r.result() for r in requests)
        replay = consume_once(db, "tok_cup_01", offline_sec)
        return [row[0] for row in rows], successes, replay


if __name__ == "__main__":
    for seconds in (45, 60, 90):
        pit, count, replay = run_lab(seconds)
        ok = pit == ["ev_01", "ev_02"] and count == int(seconds < 60) and not replay
        print(f"[CH14 SQLite WAL] PIT 정합 이벤트={pit} | 재연결={seconds}초 / TTL=60초 | "
              f"동시 2건 중 승인={count} | 중복 소비 차단={not replay} | "
              f"{'만료 차단' if seconds >= 60 else '유효'} -> {'PASS' if ok else 'FAIL'}")
        if not ok:
            raise RuntimeError("시점 정합 또는 승인 검증에 실패했습니다.")
