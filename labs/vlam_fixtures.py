#!/usr/bin/env python3
"""『VLAM 서비스 구축』 제13~16장 풀스택 연동용 샘플 센서·이벤트·전력 픽스처 자동 로더 (무료 CPU 100% 동작)"""

from __future__ import annotations
import hashlib
import json
import math
import tempfile
from pathlib import Path

FIXTURE_DIR = Path(tempfile.gettempdir()) / "vlam_fixtures"


def ensure_fixtures(base_dir: Path = FIXTURE_DIR) -> dict[str, Path]:
    """실습용 멀티모달 센서·이벤트·전력 계측 픽스처 4종을 자동 생성하고 경로 사전을 반환합니다."""
    base_dir.mkdir(parents=True, exist_ok=True)

    # 1) CH13: 공개 VLA 양자화(FP16 vs Q4_K_M) + stats.json SHA-256 Lock 번들
    stats_obj = {
        "action_dim": 7,
        "frame": "base_link",
        "q01": [-0.25, -0.25, -0.20, -0.50, -0.50, -0.80, 0.0],
        "q99": [0.25, 0.25, 0.30, 0.50, 0.50, 0.80, 1.0],
    }
    stats_bytes = json.dumps(stats_obj, sort_keys=True).encode("utf-8")
    ch13_path = base_dir / "ch13_openvla_q4_bundle.json"
    ch13_path.write_text(json.dumps({
        "model_id": "openvla-7b-oft-q4_k_m",
        "stats_json": stats_obj,
        "stats_sha256": hashlib.sha256(stats_bytes).hexdigest(),
        "fp16_actions": [0.124, -0.082, 0.195, 0.012, -0.034, 0.210, 1.0],
        "q4_actions":   [0.121, -0.080, 0.192, 0.014, -0.032, 0.207, 1.0],
        "vram_gb": 4.85,
        "p95_infer_ms": 78.4,
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    # 2) CH14: 스마트글래스 1인칭 컵 파지 이벤트 스트림 (PIT 시점 정합 + 승인 토큰)
    ch14_path = base_dir / "ch14_smartglasses_events.jsonl"
    events = [
        {"event_id": "ev_01", "actor": "user_a", "cue": "tea_recipe_open", "event_time": 100.0, "available_at": 100.2, "token_id": "tok_cup_01"},
        {"event_id": "ev_02", "actor": "user_a", "cue": "reach_blue_mug",  "event_time": 101.5, "available_at": 101.8, "token_id": "tok_cup_01"},
        {"event_id": "ev_03_delayed", "actor": "user_a", "cue": "cancel_order", "event_time": 101.2, "available_at": 106.5, "token_id": "tok_cup_01"},
    ]
    ch14_path.write_text("\n".join(json.dumps(e, ensure_ascii=False) for e in events) + "\n", encoding="utf-8")

    # 3) CH15: 500ms 선제 추론 + 257채널 리그 어택 타이밍(0~400ms, 20ms 간격) + 에코 프레임
    timeline = []
    for t_ms in range(0, 420, 20):
        vel = round(math.exp(-((t_ms - 200.0) ** 2) / (2 * 45.0 ** 2)), 4)
        timeline.append({"t_ms": t_ms, "rig_257_norm_vel": vel})
    ch15_path = base_dir / "ch15_presence_257ch_trace.json"
    ch15_path.write_text(json.dumps({
        "turn_id": "turn_070_sip_01",
        "preemptive_hit": True,
        "t1_vad_end_ms": 0,
        "t5_ws_render_ms": 375,
        "echo_cosine_sim": 0.94,
        "tts_playing": True,
        "rig_trace": timeline,
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    # 4) CH16: RTX 4050 Laptop 6GB 30분 연속 구동 전력·온도·VRAM 계측 로그
    ch16_path = base_dir / "ch16_rtx4050_6gb_telemetry.jsonl"
    rows = []
    for minute in range(0, 35, 5):
        rows.append({
            "minute": minute,
            "vram_weights_gb": 3.40,
            "vram_vision_gb": 0.65,
            "vram_kv_gb": 0.55,
            "vram_runtime_gb": 0.65,
            "power_active_w": round(32.5 + minute * 0.08, 2),
            "power_idle_w": 8.2,
            "temp_c": round(64.0 + minute * 0.35, 1),
            "completed_tasks_5m": 150 if minute else 0,  # 0분은 측정 시작점
        })
    ch16_path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")

    return {
        "ch13": ch13_path,
        "ch14": ch14_path,
        "ch15": ch15_path,
        "ch16": ch16_path,
    }


def read_fixture(chapter: str) -> str:
    """한 번 실행할 때만 쓰는 데이터. 다른 실습과 파일을 공유하지 않는다."""
    with tempfile.TemporaryDirectory(prefix="vlam-") as tmp:
        return ensure_fixtures(Path(tmp))[chapter].read_text(encoding="utf-8")


if __name__ == "__main__":
    paths = ensure_fixtures()
    print("자동 생성된 샘플 센서·이벤트 픽스처 4종:")
    for k, p in paths.items():
        print(f"  - {k}: {p} ({p.stat().st_size:,} bytes)")
