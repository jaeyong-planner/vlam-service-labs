#!/usr/bin/env python3
"""『VLAM 서비스 구축』 제15장. 500ms 선제 추론 & 257채널 0.2초 어택 타이밍 검증"""

import json, sys
from pathlib import Path
if "__file__" in globals():
    sys.path.insert(0, str(Path(__file__).parent))
from vlam_fixtures import ensure_fixtures

trace = json.loads(ensure_fixtures()["ch15"].read_text(encoding="utf-8"))
peak_pt = max(trace["rig_trace"], key=lambda x: x["rig_257_norm_vel"])
echo_blocked = bool(trace["tts_playing"] and trace["echo_cosine_sim"] >= 0.85)
turn_ok = (trace["t5_ws_render_ms"] <= 500) and (160 <= peak_pt["t_ms"] <= 240) and echo_blocked
print(f"[CH15 픽스처 검증] 종단 응답={trace['t5_ws_render_ms']}ms (<=500ms) | 257채널 어택 피크={peak_pt['t_ms']}ms | 자가음성 에코 차단={echo_blocked} -> {'PASS' if turn_ok else 'FAIL'}")
