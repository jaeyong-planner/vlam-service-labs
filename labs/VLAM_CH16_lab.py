#!/usr/bin/env python3
"""『VLAM 서비스 구축』 제16장. 6GB 로컬 온프레미스 VRAM 예산 및 8시간 전력(Wh) 계측"""

import json, sys
from pathlib import Path
if "__file__" in globals():
    sys.path.insert(0, str(Path(__file__).parent))
from vlam_fixtures import ensure_fixtures

rows = [json.loads(ln) for ln in ensure_fixtures()["ch16"].read_text(encoding="utf-8").splitlines() if ln.strip()]
peak_vram = max(r["vram_weights_gb"] + r["vram_vision_gb"] + r["vram_kv_gb"] + r["vram_runtime_gb"] for r in rows)
peak_temp = max(r["temp_c"] for r in rows)
avg_w = sum(r["power_active_w"] for r in rows) / len(rows)
total_tasks = sum(r["completed_tasks_5m"] for r in rows)
energy_wh = avg_w * (30.0 / 60.0)
tasks_per_wh = round(total_tasks / energy_wh, 1)
print(f"[CH16 30분 연속 픽스처 검증] 최대 VRAM={peak_vram:.2f}/6.00GB | 최고 온도={peak_temp}C | 평균 전력={avg_w:.1f}W | 효율={tasks_per_wh} Tasks/Wh -> {'PASS' if peak_vram <= 5.6 and peak_temp < 82.0 else 'FAIL'}")
