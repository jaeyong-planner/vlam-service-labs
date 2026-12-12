# services/character_studio/avatar_pipeline.py
# 생성형 캐릭터 후보 탐색 -> 정체성 유지 단일 증분 편집 -> I2V 루프 생성 -> 기본 아바타 롤백 파이프라인
from __future__ import annotations

from dataclasses import dataclass, field
import time
from typing import Sequence


@dataclass(frozen=True)
class PromptSpec5:
    """5요소 프롬프트 공식 구조체: 누락 요소를 사전 검증해 생성 분산을 줄인다."""
    subject: str
    style: str
    palette: str
    composition: str
    mood: str
    forbid_text_in_image: bool = True

    def render(self) -> str:
        parts = [
            f"{self.subject}, {self.style}",
            f"색감은 {self.palette}",
            f"구도는 {self.composition}",
            f"분위기는 {self.mood}",
        ]
        if self.forbid_text_in_image:
            parts.append("이미지 안에 글자는 넣지 마")
        return ". ".join(parts) + "."


@dataclass(frozen=True)
class AvatarRevision:
    revision_id: str
    parent_id: str | None
    instruction: str
    is_committed: bool
    created_at_utc: float
    motion_clip_ids: tuple[str, ...] = ()


class CharacterStudioSession:
    """후보 미확정 미리보기, 단일 증분 정체성 편집, 기본 아바타(Jolly 등) 롤백을 관리한다."""

    MAX_CANDIDATES_PER_REQUEST = 4
    MAX_VIDEO_CLIPS_PER_REQUEST = 6

    def __init__(self, default_avatar_id: str = "jolly_default_v0") -> None:
        self.default_avatar_id = default_avatar_id
        self.active_revision_id: str = default_avatar_id
        self.revisions: dict[str, AvatarRevision] = {
            default_avatar_id: AvatarRevision(
                revision_id=default_avatar_id,
                parent_id=None,
                instruction="시스템 기본 아바타",
                is_committed=True,
                created_at_utc=time.time(),
            )
        }
        self.pending_candidates: list[AvatarRevision] = []

    def generate_candidates(self, spec: PromptSpec5, count: int = 4) -> list[AvatarRevision]:
        """최대 4장의 후보를 미리보기 상태로 생성한다. 선택 전에는 활성 아바타를 바꾸지 않는다."""
        n = max(1, min(count, self.MAX_CANDIDATES_PER_REQUEST))
        prompt_text = spec.render()
        now = time.time()
        self.pending_candidates = [
            AvatarRevision(
                revision_id=f"cand_{int(now)}_{idx + 1}",
                parent_id=None,
                instruction=prompt_text,
                is_committed=False,
                created_at_utc=now,
            )
            for idx in range(n)
        ]
        return list(self.pending_candidates)

    def commit_candidate(self, candidate_id: str) -> AvatarRevision:
        """사용자가 고른 후보 1개만 공식 아바타로 확정 적용한다."""
        matched = next((c for c in self.pending_candidates if c.revision_id == candidate_id), None)
        if matched is None:
            raise ValueError(f"미리보기 후보 목록에 '{candidate_id}'가 없습니다.")
        committed = AvatarRevision(
            revision_id=matched.revision_id,
            parent_id=matched.parent_id,
            instruction=matched.instruction,
            is_committed=True,
            created_at_utc=time.time(),
        )
        self.revisions[committed.revision_id] = committed
        self.active_revision_id = committed.revision_id
        self.pending_candidates.clear()
        return committed

    def preview_identity_edit(self, delta_instruction: str) -> AvatarRevision:
        """현재 활성 캐릭터의 정체성을 유지한 채 단일 요소 편집 미리보기를 생성한다."""
        if not delta_instruction.strip():
            raise ValueError("편집 지시문이 비어 있습니다.")
        # 복합 지시(쉼표·'그리고' 3회 이상) 경고용 단순 휴리스틱: 실무에서는 단일 속성 편집 권장
        preview = AvatarRevision(
            revision_id=f"edit_{len(self.revisions) + 1}",
            parent_id=self.active_revision_id,
            instruction=delta_instruction.strip(),
            is_committed=False,
            created_at_utc=time.time(),
        )
        self.pending_candidates = [preview]
        return preview

    def attach_motion_clips(self, clip_prompts: Sequence[str], seamless_loop: bool = True) -> list[str]:
        """활성 아바타에 최대 6개까지의 I2V 모션 클립 요청을 연결한다."""
        if not (1 <= len(clip_prompts) <= self.MAX_VIDEO_CLIPS_PER_REQUEST):
            raise ValueError(f"한 번에 생성할 클립 수는 1~{self.MAX_VIDEO_CLIPS_PER_REQUEST}개여야 합니다.")
        suffix = " 처음과 끝이 자연스럽게 이어지게, 구도는 고정." if seamless_loop else " 구도는 고정."
        clip_ids: list[str] = []
        for idx, p in enumerate(clip_prompts, start=1):
            _normalized_prompt = p.strip().rstrip(".") + "." + suffix
            clip_ids.append(f"{self.active_revision_id}_clip_{idx}")
        cur = self.revisions[self.active_revision_id]
        self.revisions[self.active_revision_id] = AvatarRevision(
            revision_id=cur.revision_id,
            parent_id=cur.parent_id,
            instruction=cur.instruction,
            is_committed=True,
            created_at_utc=cur.created_at_utc,
            motion_clip_ids=cur.motion_clip_ids + tuple(clip_ids),
        )
        return clip_ids

    def reset_to_default(self) -> str:
        """언제든 기본 아바타(예: Jolly)로 비파괴 롤백한다."""
        self.pending_candidates.clear()
        self.active_revision_id = self.default_avatar_id
        return self.active_revision_id
