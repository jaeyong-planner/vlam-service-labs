#!/usr/bin/env python3
"""『VLAM 서비스 구축』 제12장. TASK.md 완료 계약 파서 & Liar Atlas Lie Gap = 0.00 게이트"""

def evaluate_stage_gate(checked_tasks, verified_reports):
    missing = sorted(set(checked_tasks) - set(verified_reports))
    lie_gap = len(missing) / max(1, len(checked_tasks))
    return {"lie_gap": round(lie_gap, 3), "missing": missing, "promote": lie_gap == 0.0}

print(evaluate_stage_gate(["SG3-01", "SG3-02", "SG3-03"], ["SG3-01", "SG3-02", "SG3-03"]))
