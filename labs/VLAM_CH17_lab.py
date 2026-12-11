#!/usr/bin/env python3
"""『VLAM 서비스 구축』 제17장. 4계층 통합 성능평가 하네스 & Go/No-Go 배포 심의"""

def run_go_nogo(layer_scores, min_floor=80.0):
    failed = {k: v for k, v in layer_scores.items() if v < min_floor}
    return {"decision": "GO" if not failed else "NO-GO", "avg": round(sum(layer_scores.values())/4, 1), "failed": failed}

print(run_go_nogo({"L1_perception": 89.2, "L2_memory": 94.0, "L3_mcp_pass_k": 84.5, "L4_edge_sla": 91.0}))
