#!/usr/bin/env python3
"""『VLAM 서비스 구축』 제10장. MCP RFC 9110 Idempotency-Key 멱등성 실행 게이트"""

receipt_store = {}
exec_count = 0

def call_mcp_tool(idem_key, payload):
    global exec_count
    if idem_key in receipt_store:
        return {"status": "IDEMPOTENT_REPLAY", "receipt": receipt_store[idem_key]}
    exec_count += 1
    receipt_store[idem_key] = {"order_id": f"ORD-{exec_count:03d}", "payload": payload}
    return {"status": "EXECUTED", "receipt": receipt_store[idem_key]}

for _ in range(3):
    print(call_mcp_tool("req-2026-001", {"item": "blue_mug_repack"}))
print("실제 실행 횟수:", exec_count)
