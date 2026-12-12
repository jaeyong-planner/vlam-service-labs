# services/ops/governance_auditor.py
# LLMOps 분포 드리프트(PSI) 경보 + 5중 저장소 삭제 전파 무결성 자동 감사기
from __future__ import annotations

from dataclasses import dataclass, asdict
import hashlib
import math
from typing import Mapping, Protocol, Sequence

class SearchableStore(Protocol):
    store_name: str

    def count_hits_by_session(self, session_id: str) -> int:
        ...

    def count_hits_by_canary_token(self, canary_token: str) -> int:
        ...

@dataclass(frozen=True)
class DriftAlert:
    cohort_name: str
    psi_value: float
    severity: str               # "STABLE" | "WARN_SAMPLE" | "CRITICAL_MITIGATE"
    recommended_action: str

@dataclass(frozen=True)
class DeletionAuditResult:
    session_id_hash: str
    passed: bool
    tombstone_present: bool
    residual_hits_by_store: dict[str, int]
    violations: list[str]

def compute_psi(expected_probs: Sequence[float], actual_probs: Sequence[float], eps: float = 1e-6) -> float:
    """기준선 분포(expected)와 현재 분포(actual) 간 PSI(Population Stability Index)를 계산한다.
    0으로 나누기나 log(0)을 막기 위해 극소값 eps로 안전하게 클리핑한다.
    """
    if len(expected_probs) != len(actual_probs) or not expected_probs:
        raise ValueError("expected_probs와 actual_probs는 길이가 같은 비어 있지 않은 시퀀스여야 한다.")
    psi = 0.0
    for e_raw, a_raw in zip(expected_probs, actual_probs):
        e = max(e_raw, eps)
        a = max(a_raw, eps)
        psi += (a - e) * math.log(a / e)
    return round(psi, 4)

def evaluate_cohort_drift(
    cohort_name: str,
    expected_probs: Sequence[float],
    actual_probs: Sequence[float],
) -> DriftAlert:
    """PSI 임계치(0.10 / 0.25)에 따라 드리프트 경보와 자동 완화 조치를 결정한다."""
    psi = compute_psi(expected_probs, actual_probs)
    if psi >= 0.25:
        return DriftAlert(
            cohort_name=cohort_name,
            psi_value=psi,
            severity="CRITICAL_MITIGATE",
            recommended_action=(
                "보류 임계치 +0.14 상향(침묵 우선), 비식별 실패 샘플링 확대, "
                "직전 4종 정상 번들 롤백 검토"
            ),
        )
    if psi >= 0.10:
        return DriftAlert(
            cohort_name=cohort_name,
            psi_value=psi,
            severity="WARN_SAMPLE",
            recommended_action="코호트 취소율·다양성 엔트로피 집중 감시 및 주간 리뷰 편입",
        )
    return DriftAlert(
        cohort_name=cohort_name,
        psi_value=psi,
        severity="STABLE",
        recommended_action="정상 운영 유지",
    )

def audit_deletion_propagation(
    session_id: str,
    canary_token: str,
    stores: Sequence[SearchableStore],
    tombstone_lookup: Mapping[str, bool],
) -> DeletionAuditResult:
    """삭제 요청된 세션이 모든 파생 저장소(SQLite·FTS5·벡터·원격)에서 0건인지 검증한다.
    감사 로그에는 원본 session_id 대신 SHA-256 해시만 기록해 2차 개인정보 노출을 막는다.
    """
    sid_hash = hashlib.sha256(session_id.encode("utf-8")).hexdigest()[:16]
    residuals: dict[str, int] = {}
    violations: list[str] = []

    for store in stores:
        by_sid = store.count_hits_by_session(session_id)
        by_tok = store.count_hits_by_canary_token(canary_token)
        total_hits = by_sid + by_tok
        residuals[store.store_name] = total_hits
        if total_hits > 0:
            violations.append(
                f"[S0] 저장소 '{store.store_name}' 삭제 잔존 탐지 "
                f"(session_hits={by_sid}, canary_hits={by_tok})"
            )

    tombstone_ok = bool(tombstone_lookup.get(sid_hash, False))
    if not tombstone_ok:
        violations.append(
            "[S0] 원격 Tombstone 표지 누락: 오프라인 기기 재연결 시 좀비 복원 위험"
        )

    return DeletionAuditResult(
        session_id_hash=sid_hash,
        passed=len(violations) == 0,
        tombstone_present=tombstone_ok,
        residual_hits_by_store=residuals,
        violations=violations,
    )
