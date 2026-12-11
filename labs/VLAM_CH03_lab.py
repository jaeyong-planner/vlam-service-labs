#!/usr/bin/env python3
"""『VLAM 서비스 구축』 제3장. 단순 회귀(평균화 실패) vs Action Chunking 시간 앙상블"""

import numpy as np

def temporal_ensemble(chunks, k=0.05):
    w = np.exp(-k * np.arange(len(chunks)))
    w /= w.sum()
    return np.sum([wi * np.asarray(ci) for wi, ci in zip(w, chunks)], axis=0)

left_path, right_path = np.array([-0.5, 0.4]), np.array([0.5, 0.4])
print("단순 평균(중앙 장애물 충돌):", (left_path + right_path) / 2)
print("Action Chunking 시간 앙상블:", np.round(temporal_ensemble([[0.48, 0.39], [0.51, 0.41], [0.50, 0.40]]), 4))
