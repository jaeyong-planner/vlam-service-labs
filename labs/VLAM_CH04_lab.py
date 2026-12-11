#!/usr/bin/env python3
"""『VLAM 서비스 구축』 제4장. 시연 데이터 매니페스트 정제 및 6계층 단위 검증"""

episodes = [
    {"ep_id": "ep_001", "hz": 30, "frames": 450, "nan_frames": 0, "frame_ref": "base_link"},
    {"ep_id": "ep_002", "hz": 10, "frames": 120, "nan_frames": 4, "frame_ref": "camera_opt"},
    {"ep_id": "ep_003", "hz": 30, "frames": 510, "nan_frames": 0, "frame_ref": "base_link"},
]
clean = [e for e in episodes if e["hz"] >= 20 and e["nan_frames"] == 0 and e["frame_ref"] == "base_link"]
print(f"정제 통과: {len(clean)}/{len(episodes)} 에피소드, 총 프레임={sum(e['frames'] for e in clean)}")
