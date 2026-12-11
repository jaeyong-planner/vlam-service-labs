#!/usr/bin/env python3
"""『VLAM 서비스 구축』 제7장. 상용 API vs 공개 VLA 12개월 TCO 비교 계산기"""

def compare_tco_12m(daily_k_calls=60, api_unit_10k=0.35, local_monthly_10k=250):
    api_12m = daily_k_calls * 30 * 12 * api_unit_10k
    hybrid_12m = (local_monthly_10k * 0.7 + daily_k_calls * 30 * api_unit_10k * 0.2) * 12
    return {"api_12m_10k_krw": round(api_12m), "hybrid_12m_10k_krw": round(hybrid_12m), "saving_pct": round((1 - hybrid_12m/api_12m)*100, 1)}

print(compare_tco_12m())
