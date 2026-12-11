#!/usr/bin/env python3
"""『VLAM 서비스 구축』 제9장. 시점 정합(Point-in-Time) 피처 조인 & 미래 누수 0건 검증"""

events = [
    {"id": "e1", "event_time": 100, "available_at": 104, "val": "mug_grasped"},
    {"id": "e2", "event_time": 105, "available_at": 115, "val": "placed_lower"},
]
as_of = 108
pit_rows = [e for e in events if e["available_at"] <= as_of]
naive_rows = [e for e in events if e["event_time"] <= as_of]
print("PIT 조인(누수 0건):", [r["id"] for r in pit_rows], "| 단순 조인(누수 발생):", [r["id"] for r in naive_rows])
