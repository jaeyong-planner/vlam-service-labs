# tools/bench/vram_thermal_governor.py
# 6GB 로컬 온프레미스 VLAM 자동 프로파일링 + 3단계 열 거버너 판정기
from __future__ import annotations

from dataclasses import dataclass, asdict
from enum import Enum
import json
import statistics
import subprocess
import time
from typing import Callable

class ThermalState(str, Enum):
    GREEN = "green"      # 정상: 1080p 키프레임 2fps, 기본 문맥 4096
    AMBER = "amber"      # 주의: 720p 축소, 선제 추론 비활성화
    RED = "red"          # 위험: 핵심 텍스트 판정만 유지, GPU 쿨다운 대기

@dataclass(frozen=True)
class TelemetrySample:
    turn_idx: int
    timestamp_utc: float
    vram_used_mib: int
    vram_total_mib: int
    gpu_temp_c: float
    gpu_power_w: float
    ttft_ms: float
    tps: float
    thermal_state: str

@dataclass(frozen=True)
class ProfileVerdict:
    passed: bool
    peak_vram_mib: int
    peak_vram_ratio: float
    peak_temp_c: float
    tps_first3_avg: float
    tps_last3_avg: float
    tps_degradation_pct: float
    avg_gpu_power_w: float
    failure_reasons: list[str]

def query_nvidia_smi() -> tuple[int, int, float, float]:
    """nvidia-smi로 (vram_used_mib, vram_total_mib, temp_c, power_w)를 읽는다.
    GPU가 없는 CI 환경에서는 결정적 목(Mock) 대신 명시적 예외를 올려 오판단을 막는다.
    """
    cmd = [
        "nvidia-smi",
        "--query-gpu=memory.used,memory.total,temperature.gpu,power.draw",
        "--format=csv,noheader,nounits",
    ]
    raw = subprocess.check_output(cmd, text=True, timeout=3.0).strip().splitlines()[0]
    used_s, total_s, temp_s, pwr_s = [part.strip() for part in raw.split(",")]
    return int(float(used_s)), int(float(total_s)), float(temp_s), float(pwr_s)

class HysteresisThermalGovernor:
    """온도 경계에서 모드가 1초마다 깜빡이는 현상(Chattering)을 막기 위해
    진입 임계치와 복귀 임계치에 4~5°C 히스테리시스를 둔 3단계 열 거버너.
    """

    def __init__(
        self,
        amber_enter_c: float = 80.0,
        amber_exit_c: float = 75.0,
        red_enter_c: float = 85.0,
        red_exit_c: float = 79.0,
    ) -> None:
        self.amber_enter_c = amber_enter_c
        self.amber_exit_c = amber_exit_c
        self.red_enter_c = red_enter_c
        self.red_exit_c = red_exit_c
        self.state = ThermalState.GREEN

    def update(self, gpu_temp_c: float) -> ThermalState:
        if self.state == ThermalState.GREEN:
            if gpu_temp_c >= self.red_enter_c:
                self.state = ThermalState.RED
            elif gpu_temp_c >= self.amber_enter_c:
                self.state = ThermalState.AMBER
        elif self.state == ThermalState.AMBER:
            if gpu_temp_c >= self.red_enter_c:
                self.state = ThermalState.RED
            elif gpu_temp_c <= self.amber_exit_c:
                self.state = ThermalState.GREEN
        elif self.state == ThermalState.RED:
            if gpu_temp_c <= self.red_exit_c:
                self.state = ThermalState.AMBER
        return self.state

def run_sustained_profile(
    infer_fn: Callable[[int, ThermalState], tuple[float, float]],
    turns: int = 24,
    vram_ratio_limit: float = 0.88,
    max_degradation_pct: float = 20.0,
    temp_limit_c: float = 85.0,
    telemetry_fn: Callable[[], tuple[int, int, float, float]] = query_nvidia_smi,
) -> tuple[ProfileVerdict, list[TelemetrySample]]:
    """지속 부하(기본 24회)를 수행하고 6GB VRAM·열 안정성 합격 여부를 판정한다.
    infer_fn(turn_idx, thermal_state) -> (ttft_ms, tokens_per_sec)
    """
    governor = HysteresisThermalGovernor()
    samples: list[TelemetrySample] = []

    for idx in range(1, turns + 1):
        used_mib, total_mib, temp_c, power_w = telemetry_fn()
        state = governor.update(temp_c)
        ttft_ms, tps = infer_fn(idx, state)
        # 추론 직후 피크 VRAM과 온도를 한 번 더 읽어 최악치를 포착
        used_post, total_post, temp_post, power_post = telemetry_fn()
        samples.append(
            TelemetrySample(
                turn_idx=idx,
                timestamp_utc=time.time(),
                vram_used_mib=max(used_mib, used_post),
                vram_total_mib=total_post,
                gpu_temp_c=max(temp_c, temp_post),
                gpu_power_w=max(power_w, power_post),
                ttft_ms=ttft_ms,
                tps=tps,
                thermal_state=state.value,
            )
        )

    peak_vram = max(s.vram_used_mib for s in samples)
    total_vram = samples[0].vram_total_mib
    peak_ratio = peak_vram / max(total_vram, 1)
    peak_temp = max(s.gpu_temp_c for s in samples)
    first3 = statistics.mean(s.tps for s in samples[:3])
    last3 = statistics.mean(s.tps for s in samples[-3:])
    degradation_pct = ((first3 - last3) / max(first3, 1e-6)) * 100.0
    avg_pwr = statistics.mean(s.gpu_power_w for s in samples)

    reasons: list[str] = []
    if peak_ratio > vram_ratio_limit:
        reasons.append(
            f"VRAM 점유율 초과: {peak_vram}/{total_vram} MiB ({peak_ratio:.1%} > {vram_ratio_limit:.0%})"
        )
    if degradation_pct > max_degradation_pct:
        reasons.append(
            f"지속 부하 처리량 저하 초과: {degradation_pct:.1f}% (초기 {first3:.1f} -> 후반 {last3:.1f} tok/s)"
        )
    if peak_temp >= temp_limit_c:
        reasons.append(f"GPU 피크 온도 임계 초과: {peak_temp:.1f}C >= {temp_limit_c:.1f}C")

    verdict = ProfileVerdict(
        passed=len(reasons) == 0,
        peak_vram_mib=peak_vram,
        peak_vram_ratio=round(peak_ratio, 4),
        peak_temp_c=round(peak_temp, 1),
        tps_first3_avg=round(first3, 2),
        tps_last3_avg=round(last3, 2),
        tps_degradation_pct=round(degradation_pct, 2),
        avg_gpu_power_w=round(avg_pwr, 2),
        failure_reasons=reasons,
    )
    return verdict, samples

def dump_profile_report(path: str, verdict: ProfileVerdict, samples: list[TelemetrySample]) -> None:
    payload = {
        "verdict": asdict(verdict),
        "samples": [asdict(s) for s in samples],
    }
    with open(path, "w", encoding="utf-8") as fp:
        json.dump(payload, fp, ensure_ascii=False, indent=2)
