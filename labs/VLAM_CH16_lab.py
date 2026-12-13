#!/usr/bin/env python3
"""『VLAM 서비스 구축』 제16장. 6GB 로컬 온프레미스 VRAM 예산 및 30분 전력(Wh) 계측"""

import json

if __package__:
    from .vlam_fixtures import read_fixture
else:
    from vlam_fixtures import read_fixture

def within_limits(peak_mib, peak_c, tasks_per_wh):
    """교재의 배터리 모드 예제. 최종 표시값으로 반올림하기 전에 판정한다."""
    return peak_mib <= 5406 and peak_c < 85 and tasks_per_wh >= 35


if __name__ == "__main__":
    rows = [json.loads(line) for line in read_fixture("ch16").splitlines() if line.strip()]
    # 샘플의 *_gb 필드는 6 GiB GPU의 이진 단위 용량으로 해석한다.
    peak_vram = max(r["vram_weights_gb"] + r["vram_vision_gb"] +
                    r["vram_kv_gb"] + r["vram_runtime_gb"] for r in rows)
    peak_temp = max(r["temp_c"] for r in rows)
    # 시작 시점은 작업 구간에 포함하지 않고 전력은 시간에 따라 사다리꼴 적분한다.
    total_tasks = sum(r["completed_tasks_5m"] for r in rows[1:])
    energy_wh = sum((a["power_active_w"] + b["power_active_w"]) / 2 *
                    (b["minute"] - a["minute"]) / 60 for a, b in zip(rows, rows[1:]))
    avg_w = energy_wh * 60 / (rows[-1]["minute"] - rows[0]["minute"])
    efficiency = total_tasks / energy_wh
    ok = within_limits(peak_vram * 1024, peak_temp, efficiency)
    print(f"[CH16 배터리 모드 예제] 최대 VRAM={peak_vram * 1024:.0f}MiB | "
          f"최고 온도={peak_temp}C | 평균 전력={avg_w:.1f}W | 완료={total_tasks}건 | "
          f"30분={energy_wh:.2f}Wh | 8시간 추정={avg_w * 8:.1f}Wh | "
          f"효율={efficiency:.1f} Tasks/Wh -> {'PASS' if ok else 'FAIL'}")
