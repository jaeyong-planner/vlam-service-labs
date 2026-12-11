#!/usr/bin/env python3
"""『VLAM 서비스 구축』 제18장. 잊힐 권리 delete_session() 연쇄 삭제 전파 검증"""

def delete_session_cascade(sql_db, vec_index, audit_log, session_id):
    sql_db.pop(session_id, None)
    vec_index.pop(session_id, None)
    audit_log.append({"tombstone": session_id, "pii": None})
    residual = int(session_id in sql_db) + int(session_id in vec_index)
    return {"deletion_residual_hits": residual, "audit_tombstones": len(audit_log)}

print(delete_session_cascade({"s-42": "transcript"}, {"s-42": [0.11, -0.24]}, [], "s-42"))
