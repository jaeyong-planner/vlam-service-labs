#!/usr/bin/env python3
"""『VLAM 서비스 구축』 제11장. 다인 공유 공간 선호 충돌 해소 & W3C DPV 동의 격리"""

def resolve_shared_space(user_explicit, implicit_pref, guest_present=False, consent_active=True):
    if guest_present or not consent_active:
        return {"decision": "ASK_EACH_TIME", "memory_write": False}
    return {"decision": user_explicit or implicit_pref, "source": "explicit" if user_explicit else "implicit", "memory_write": True}

print("가족 단독:", resolve_shared_space("lower_shelf", "upper_shelf", guest_present=False))
print("게스트 동석:", resolve_shared_space("lower_shelf", "upper_shelf", guest_present=True))
