#!/usr/bin/env python3
"""『VLAM 서비스 구축』 제13장. 공개 VLA 가중치 SHA-256 Lock 무결성 및 양자화 프로파일링"""

import hashlib, json, sys
from pathlib import Path
if "__file__" in globals():
    sys.path.insert(0, str(Path(__file__).parent))
from vlam_fixtures import ensure_fixtures

bundle = json.loads(ensure_fixtures()["ch13"].read_text(encoding="utf-8"))
calc_sha = hashlib.sha256(json.dumps(bundle["stats_json"], sort_keys=True).encode("utf-8")).hexdigest()
max_q_err = max(abs(a - b) for a, b in zip(bundle["fp16_actions"], bundle["q4_actions"]))
gate_ok = (calc_sha == bundle["stats_sha256"]) and (bundle["vram_gb"] <= 5.5) and (max_q_err <= 0.01)
print(f"[CH13 픽스처 검증] 모델={bundle['model_id']} | SHA-256 일치={calc_sha == bundle['stats_sha256']} | 최대 양자화 편차={max_q_err:.4f} | VRAM={bundle['vram_gb']}GB -> {'PASS' if gate_ok else 'FAIL'}")
