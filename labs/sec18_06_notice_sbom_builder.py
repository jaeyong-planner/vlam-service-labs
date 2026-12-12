# tools/compliance/notice_sbom_builder.py
# 4계층(code·weights·dataset·figure) 상위 백본 상속 IP 검증 및 NOTICE·SBOM 자동 생성기
from __future__ import annotations

from dataclasses import dataclass
import json
from typing import Mapping, Sequence

APPROVED_STATUSES = {"approved", "approved_with_attribution"}
BLOCKED_TOKENS = ("CC-BY-NC", "AGPL", "NON-COMMERCIAL", "RESEARCH-ONLY")

@dataclass(frozen=True)
class LineageAsset:
    asset_id: str
    layer: str                  # "code" | "weights" | "dataset" | "figure"
    name: str
    version_or_sha: str
    license_spdx: str
    commercial_status: str
    attribution_text: str
    parent_asset_ids: tuple[str, ...] = ()

def check_lineage_clearance(assets: Sequence[LineageAsset]) -> tuple[bool, list[str]]:
    """각 자산과 상위 백본·학습 데이터 계보(Lineage)를 전수 검사한다."""
    by_id: Mapping[str, LineageAsset] = {a.asset_id: a for a in assets}
    errors: list[str] = []

    for asset in assets:
        lic_u = asset.license_spdx.upper()
        if any(tok in lic_u for tok in BLOCKED_TOKENS):
            errors.append(f"[IP_BLOCK] {asset.asset_id}({asset.layer}): 금지 라이선스 '{asset.license_spdx}'")
        if asset.commercial_status not in APPROVED_STATUSES:
            errors.append(f"[IP_UNAPPROVED] {asset.asset_id}({asset.layer}): 미승인 상태 '{asset.commercial_status}'")
        # 상위 백본 또는 학습 데이터셋 참조 누락·오염 상속 검사
        for pid in asset.parent_asset_ids:
            parent = by_id.get(pid)
            if parent is None:
                errors.append(f"[LINEAGE_MISSING] {asset.asset_id}의 상위 자산 '{pid}'가 대장에 누락됨")
            elif parent.commercial_status not in APPROVED_STATUSES:
                errors.append(
                    f"[LINEAGE_TAINT] {asset.asset_id}가 미승인 상위 자산 '{pid}'({parent.license_spdx})를 상속함"
                )
    return len(errors) == 0, errors

def build_notice_and_sbom(release_tag: str, assets: Sequence[LineageAsset]) -> tuple[str, str]:
    """IP 검증 통과 자산만으로 릴리스 NOTICE 문자열과 CycloneDX 경량 SBOM JSON을 생성한다."""
    ok, errors = check_lineage_clearance(assets)
    if not ok:
        raise RuntimeError("IP 클리어런스 실패로 릴리스 패키징 중단:\n" + "\n".join(errors))

    notice_lines = [f"VLAM Release {release_tag} - Third-Party & Open Asset Notices", ""]
    components = []
    for asset in assets:
        if asset.attribution_text:
            notice_lines.append(
                f"- [{asset.layer.upper()}] {asset.name} ({asset.version_or_sha}) | "
                f"License: {asset.license_spdx} | {asset.attribution_text}"
            )
        components.append({
            "type": "machine-learning-model" if asset.layer == "weights" else "data" if asset.layer == "dataset" else "library",
            "bom-ref": asset.asset_id,
            "name": asset.name,
            "version": asset.version_or_sha,
            "licenses": [{"license": {"id": asset.license_spdx}}],
            "properties": [
                {"name": "vlam:asset_layer", "value": asset.layer},
                {"name": "vlam:commercial_status", "value": asset.commercial_status},
            ],
        })

    sbom_doc = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "metadata": {"component": {"name": "vlam-service-release", "version": release_tag}},
        "components": components,
    }
    return "\n".join(notice_lines), json.dumps(sbom_doc, ensure_ascii=False, indent=2)
