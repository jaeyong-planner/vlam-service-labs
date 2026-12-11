#!/usr/bin/env python3
"""『VLAM 서비스 구축』 제5장. GUI 상태 검증과 고속 세계모델(WAM) 안전 필터"""

def wam_safety_filter(predicted_force_n, workspace_ok=True, max_force_n=12.0):
    allow = workspace_ok and predicted_force_n <= max_force_n
    return {"allow": allow, "reason": "OK" if allow else "CONTACT_FORCE_OR_BOUNDS_EXCEEDED"}

print("정상 파지:", wam_safety_filter(6.8, True))
print("충돌 위험:", wam_safety_filter(18.5, True))
