# 『VLAM 서비스 구축: 보는 AI에서 행동하는 서비스까지』 동반 실습 저장소

**[독자 실습 자료실 열기](https://jaeyong-planner.github.io/vlam-service-labs/reader.html)** · 장별 웹 실습, Colab 워크북, 부록 C.8 제품 스타터와 핸드북을 한곳에서 찾을 수 있습니다.


> **지은이**: 정재용  
> **구성**: 전 18장 인터랙티브 웹 시뮬레이션 엔진(`index.html`) + Google Colab 통합 실습 워크북(`.ipynb`) + 장별 실행 파이썬 스크립트 18종(`labs/`)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/jaeyong-planner/vlam-service-labs/blob/main/VLAM_전18장_구글코랩_실습워크북.ipynb)
[![Reader Drive Archive](https://img.shields.io/badge/Google%20Drive-독자%20전용%20실습%20자료실-1E3A5F?style=flat)](https://drive.google.com/drive/folders/1Aypmo_l4KXfiM_IuLJKpL1ZeUONtk9Us)

---

## 1. 바로 체험하기 (설치 없음 · 무료 실행)

### 방법 A · 브라우저에서 전 18장 시뮬레이터 바로 실행
1. [실습 시뮬레이터](https://jaeyong-planner.github.io/vlam-service-labs/)를 열거나 `index.html`을 브라우저로 엽니다.
2. 왼쪽 목차에서 학습 중인 장(**CH 01~18**)을 선택하고 슬라이더·토글·**장애 주입** 버튼으로 실시간 그래프, **PASS/FAIL 판정**, **JSONL 감사 로그**를 확인합니다.
3. 우측 하단 **Python 코드 영역을 클릭**하면 현재 장의 실행 코드가 즉시 클립보드에 복사됩니다. 복사·다운로드 코드는 교재 예시 입력으로 실행됩니다. 슬라이더와 장애 주입은 웹 화면에 적용됩니다.

### 방법 B · Google Colab에서 전 18장 파이썬 코드 실행
1. 상단 **Open in Colab** 배지를 클릭합니다. (또는 `VLAM_전18장_구글코랩_실습워크북.ipynb`를 내려받아 [Google Colab](https://colab.research.google.com/)의 `파일 → 노트 업로드`로 엽니다.)
2. 메뉴에서 **`런타임(Runtime)` → `모두 실행(Run all)`**을 누르거나, 원하는 장의 셀 왼쪽 **▶ 버튼(`Shift + Enter`)**을 누릅니다.
3. **유료 GPU나 외부 API 키 없이** Colab 기본 무료 CPU 런타임에서 18개 실습 셀이 모두 바로 실행됩니다.

### 방법 C · Windows PowerShell에서 실행 (교재 부록 C.8의 Python 3.12)

[최신 ZIP](https://github.com/jaeyong-planner/vlam-service-labs/archive/refs/heads/main.zip)을 내려받고 압축을 풉니다. 탐색기에서 `labs`와 `requirements.txt`가 보이는 폴더를 연 뒤 주소창에 `powershell`을 입력합니다. 일반 사용자 권한으로 실행할 수 있습니다.

```powershell
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py -X utf8 .\labs\VLAM_CH01_lab.py
& $py -X utf8 .\labs\VLAM_CH14_lab.py
```

14장은 유효 시간 60초를 기준으로 45초에 승인 1건, 60초와 90초에 승인 0건을 출력합니다. 세 줄 모두 `PASS`이고 `$LASTEXITCODE`가 0이면 정상입니다. [장별 교재 위치와 검증 방법](docs/windows.md)을 참고하세요.

**부록 C.8의 제품 스타터**는 [독자 자료실](https://drive.google.com/drive/folders/1Aypmo_l4KXfiM_IuLJKpL1ZeUONtk9Us)의 02번 ZIP에 있습니다. 제품 스타터는 그 ZIP의 `requirements.txt`로 설치합니다. 기존 자료에서 `WinError 32`가 나면 위 최신 ZIP을 별도 폴더에 풀어 실행하세요. 한 파일만 필요하면 웹 시뮬레이터에서 해당 장의 `.py`를 내려받으세요. 저장소의 13~16장은 `vlam_fixtures.py`도 함께 사용합니다.

### 방법 D · macOS 또는 Linux에서 실행 (Python 3.10+)
```bash
git clone https://github.com/jaeyong-planner/vlam-service-labs.git
cd vlam-service-labs
python3 -m pip install -r requirements.txt
python3 labs/VLAM_CH01_lab.py
```

---

## 2. 저장소 구조

```text
vlam-service-labs/
├── requirements.txt                         # 장별 실습용 NumPy
├── README.md                                # 실습 안내 및 빠른 시작 가이드
├── index.html                               # 전 18장 인터랙티브 웹 시뮬레이션·테스트 엔진 (GitHub Pages 진입점)
├── VLAM_전18장_구글코랩_실습워크북.ipynb       # 전 18장 통합 Google Colab 실행 워크북
├── deploy_to_github.sh                      # 최초 1회 GitHub 업로드 자동화 스크립트
└── labs/                                    # 장별 독립 실행 Python 스크립트 (CH 01 ~ CH 18)
    ├── vlam_fixtures.py                         # 제13~16장 샘플 센서·이벤트·전력 픽스처 자동 로더
    ├── VLAM_CH01_lab.py
    ├── ...
    └── VLAM_CH18_lab.py
```

---

## 3. 전 18장 실습 목록

| 장 | 실습 주제 | 소스 코드 |
| :---: | :--- | :--- |
| CH 01 | 제1장. 폐루프 컵 추적 & 5대 검증 간극 (`pass@k` vs `pass^k`) | [`labs/VLAM_CH01_lab.py`](labs/VLAM_CH01_lab.py) |
| CH 02 | 제2장. 7-DoF 좌표계 동차 변환 & 256-bin 행동 토큰 양자화 | [`labs/VLAM_CH02_lab.py`](labs/VLAM_CH02_lab.py) |
| CH 03 | 제3장. 단순 회귀(평균화 실패) vs Action Chunking 시간 앙상블 | [`labs/VLAM_CH03_lab.py`](labs/VLAM_CH03_lab.py) |
| CH 04 | 제4장. 시연 데이터 매니페스트 정제 및 6계층 단위 검증 | [`labs/VLAM_CH04_lab.py`](labs/VLAM_CH04_lab.py) |
| CH 05 | 제5장. GUI 상태 검증과 고속 세계모델(WAM) 안전 필터 | [`labs/VLAM_CH05_lab.py`](labs/VLAM_CH05_lab.py) |
| CH 06 | 제6장. 분포 교란 및 언어 순응(Grounding Gap) 채점 게이트 | [`labs/VLAM_CH06_lab.py`](labs/VLAM_CH06_lab.py) |
| CH 07 | 제7장. 상용 API vs 공개 VLA 12개월 TCO 비교 계산기 | [`labs/VLAM_CH07_lab.py`](labs/VLAM_CH07_lab.py) |
| CH 08 | 제8장. 5개국 공개 자산 모듈 통합 및 인터페이스 계약 검증 | [`labs/VLAM_CH08_lab.py`](labs/VLAM_CH08_lab.py) |
| CH 09 | 제9장. 시점 정합(Point-in-Time) 피처 조인 & 미래 누수 0건 검증 | [`labs/VLAM_CH09_lab.py`](labs/VLAM_CH09_lab.py) |
| CH 10 | 제10장. MCP RFC 9110 Idempotency-Key 멱등성 실행 게이트 | [`labs/VLAM_CH10_lab.py`](labs/VLAM_CH10_lab.py) |
| CH 11 | 제11장. 다인 공유 공간 선호 충돌 해소 & W3C DPV 동의 격리 | [`labs/VLAM_CH11_lab.py`](labs/VLAM_CH11_lab.py) |
| CH 12 | 제12장. TASK.md 완료 계약 파서 & Liar Atlas Lie Gap = 0.00 게이트 | [`labs/VLAM_CH12_lab.py`](labs/VLAM_CH12_lab.py) |
| CH 13 | 제13장. 공개 VLA 가중치 SHA-256 Lock 무결성 및 양자화 프로파일링 | [`labs/VLAM_CH13_lab.py`](labs/VLAM_CH13_lab.py) |
| CH 14 | 제14장. 스마트글래스 SQLite WAL + BEGIN IMMEDIATE 동시 승인과 재연결 | [`labs/VLAM_CH14_lab.py`](labs/VLAM_CH14_lab.py) |
| CH 15 | 제15장. 500ms 선제 추론 & 257채널 0.2초 어택 타이밍 검증 | [`labs/VLAM_CH15_lab.py`](labs/VLAM_CH15_lab.py) |
| CH 16 | 제16장. 6GB 로컬 온프레미스 VRAM 예산 및 30분 예제 기반 8시간 전력량 추정 | [`labs/VLAM_CH16_lab.py`](labs/VLAM_CH16_lab.py) |
| CH 17 | 제17장. 4계층 통합 성능평가 하네스 & Go/No-Go 배포 심의 | [`labs/VLAM_CH17_lab.py`](labs/VLAM_CH17_lab.py) |
| CH 18 | 제18장. 잊힐 권리 delete_session() 연쇄 삭제 전파 검증 | [`labs/VLAM_CH18_lab.py`](labs/VLAM_CH18_lab.py) |

---

## 제15~18장 2차 심화 증보 및 실전 캐릭터·감사 실습 코드
- `labs/sec15_11_avatar_pipeline.py`: 생성형 캐릭터 후보 탐색·단일 증분 정체성 유지 편집·I2V 클립·기본 아바타 롤백 파이프라인
- `labs/sec15_11_split_composite_scrub.js` · `labs/spbk_character_scrub_live_demo.html`: 스피커스(`spbk.kr`) 21프레임 WebP Split-Composite(`y=455px`) Canvas 스크러빙 및 미오(Mio) 캐릭터 실구동 데모
- `labs/sec16_07_vram_thermal_governor.py`: 6GB VRAM·히스테리시스 열 거버너·24회 지속 부하 자동 프로파일러
- `labs/sec17_05_release_gate_engine.py`: 4계층 통계 검정(윌슨 95% CI·쌍체 맥니마)·`pass^5`·최악 코호트·`Lie Gap` 통합 판정기
- `labs/sec18_06_governance_auditor.py` · `labs/sec18_06_notice_sbom_builder.py`: LLMOps PSI 드리프트·5중 저장소 삭제 전파 감사 및 4계층 IP 상속·`NOTICE`/CycloneDX SBOM 생성기

<details>
<summary>편집자용 배포 안내</summary>

### 출간 전 비공개 검수용 복제본
1. 기존 작업 폴더와 분리해 GitHub에서 **Private(비공개)** 저장소(예: `vlam-service-labs`)를 생성합니다.
2. 이 패키지 압축을 푼 폴더에서 아래 명령을 실행합니다(또는 `./deploy_to_github.sh <저장소_URL>`):
   ```bash
   git init -b main
   git add .
   git commit -m "Add VLAM 18-chapter interactive simulator, Colab workbook, and README"
   git remote add origin <비공개_복제본_URL>
   git push -u origin main
   ```
3. 편집자·베타 독자는 **Settings → Collaborators**에서 GitHub 아이디로 초대합니다.

### 독자용 링크 관리

공개 저장소와 GitHub Pages는 누구나 열 수 있습니다. 검색 제한 설정만으로 접근을 제한할 수 없습니다. 링크를 아는 모든 사용자가 열 수 있도록 설정한 Drive 문서와 Colab 워크북도 재공유될 수 있으므로 비공개 검수본과 구분하세요.

</details>
