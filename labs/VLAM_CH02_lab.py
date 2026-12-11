#!/usr/bin/env python3
"""『VLAM 서비스 구축』 제2장. 7-DoF 좌표계 동차 변환 & 256-bin 행동 토큰 양자화"""

import numpy as np

def quantize_7dof(action_vec, lo=-1.0, hi=1.0, bins=256):
    arr = np.asarray(action_vec, dtype=float)
    idx = np.clip(np.round((arr - lo) / (hi - lo) * (bins - 1)), 0, bins - 1).astype(int)
    recon = lo + idx / (bins - 1) * (hi - lo)
    return idx.tolist(), np.round(np.abs(arr - recon), 5).tolist()

tokens, err = quantize_7dof([0.12, -0.34, 0.08, 0.01, -0.02, 0.45, 1.0])
print("256-bin 토큰:", tokens)
print("복원 오차:", err)
