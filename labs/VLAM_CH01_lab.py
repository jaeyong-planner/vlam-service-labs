#!/usr/bin/env python3
"""『VLAM 서비스 구축』 제1장. 폐루프 컵 추적 & 5대 검증 간극 (`pass@k` vs `pass^k`)"""

import numpy as np

def simulate_closed_loop(p_single=0.92, k=5, occlusion=0.10, closed_loop=True, trials=2000, seed=42):
    rng = np.random.default_rng(seed)
    eff_p = p_single * (1 - occlusion * (0.35 if closed_loop else 0.90))
    runs = rng.random((trials, k)) < eff_p
    pass_pow_k = float(np.all(runs, axis=1).mean())
    pass_at_k = float(1.0 - (1.0 - eff_p) ** k)
    gate = 'PASS' if (closed_loop and pass_pow_k >= 0.50) else 'FAIL'
    return {'eff_p': round(eff_p, 3), 'pass@k': round(pass_at_k, 3), 'pass^k': round(pass_pow_k, 3), 'gate': gate}

print('폐루프 검증(정상):', simulate_closed_loop(p_single=0.92, occlusion=0.10, closed_loop=True))
print('개방 루프(장애 주입):', simulate_closed_loop(p_single=0.75, occlusion=0.35, closed_loop=False))
