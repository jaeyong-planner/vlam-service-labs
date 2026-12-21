<!-- liar-atlas-schema: v1.0 -->
# NEXUS-H1 실습 랩 회귀 검증

## 1. GOAL

### [G-01] 28개 차시의 링크를 보존하고 실습 코드의 실행과 판정을 일치시킨다
- **Success Metric**: Chrome에서 28개 차시 실행 완료, 콘솔 오류와 화면 가로 넘침 0건
- **Priority**: `critical`

## 2. ROADMAP

### [P-01] 실습 엔진과 보호본의 동작 검증
- **Linked Goals**: `G-01`
- **Target Tasks**: `T-001`

## 3. WORKFLOW

### [W-01] 기존 동작 재현, 수정, 회귀 검증, 독립 리뷰와 배포 확인
- **Order**: `1`

## 4. TASK

### - [x] [T-001] 학생용 3D 실습 랩의 차시 선택, 실행 제어와 결과 검증 보강
- **@goal**: `G-01`
- **@phase**: `P-01`
- **@stage**: `W-01`
- **@artifacts**:
  - `3d-lab/index.html`
  - `docs/3d-lab-checks.json`
- **@tests**:
  - `tests/verify_3d_lab.py`
- **Acceptance Criteria**:
  - `[AC-001-1]` **file_exists**: `3d-lab/index.html` 보호본과 기존 lesson 쿼리 형식을 유지한다
  - `[AC-001-2]` **file_exists**: `docs/3d-lab-checks.json`에 Chrome의 파일 및 서버 모드 검증 결과가 존재한다
  - `[AC-001-3]` **test_pass**: `tests/verify_3d_lab.py`에서 28강 실행, 잘못된 입력, 중단, 375px 및 1440px 검증을 통과한다
