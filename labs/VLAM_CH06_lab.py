#!/usr/bin/env python3
"""『VLAM 서비스 구축』 제6장. 분포 교란 및 언어 순응(Grounding Gap) 채점 게이트"""

def evaluate_grounding(lab_acc=91.0, shifted_acc=72.0, counterfactual_acc=82.0):
    drop = round(lab_acc - shifted_acc, 1)
    gap = round(lab_acc - counterfactual_acc, 1)
    return {"shift_drop_pp": drop, "grounding_gap_pp": gap, "gate": "PASS" if gap <= 15.0 and shifted_acc >= 65.0 else "FAIL"}

print(evaluate_grounding())
