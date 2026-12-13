# Windows 실습과 교재 대조표

**교재에서 실습을 찾는 법**

895쪽 통합 인쇄본의 각 장 끝에서 실행 파일명이 인쇄된 쪽을 표시했습니다. 전자책은 절 번호로 찾으세요. 각 장에서 ‘앞부속 5쪽’으로 안내한 QR 표 0-3은 이 판본의 **6쪽**에 있습니다.

| 장 | 실습 절 | 인쇄본 쪽 | 실행 파일 |
|---:|---:|---:|---|
| 1 | 1.9 | 59 | [VLAM_CH01_lab.py](../labs/VLAM_CH01_lab.py) |
| 2 | 2.9 | 97 | [VLAM_CH02_lab.py](../labs/VLAM_CH02_lab.py) |
| 3 | 3.8 | 137 | [VLAM_CH03_lab.py](../labs/VLAM_CH03_lab.py) |
| 4 | 4.8 | 177 | [VLAM_CH04_lab.py](../labs/VLAM_CH04_lab.py) |
| 5 | 5.8 | 214 | [VLAM_CH05_lab.py](../labs/VLAM_CH05_lab.py) |
| 6 | 6.8 | 251 | [VLAM_CH06_lab.py](../labs/VLAM_CH06_lab.py) |
| 7 | 7.8 | 290 | [VLAM_CH07_lab.py](../labs/VLAM_CH07_lab.py) |
| 8 | 8.9 | 327 | [VLAM_CH08_lab.py](../labs/VLAM_CH08_lab.py) |
| 9 | 9.8 | 370 | [VLAM_CH09_lab.py](../labs/VLAM_CH09_lab.py) |
| 10 | 10.9 | 411 | [VLAM_CH10_lab.py](../labs/VLAM_CH10_lab.py) |
| 11 | 11.9 | 450 | [VLAM_CH11_lab.py](../labs/VLAM_CH11_lab.py) |
| 12 | 12.9 | 492 | [VLAM_CH12_lab.py](../labs/VLAM_CH12_lab.py) |
| 13 | 13.9 | 531 | [VLAM_CH13_lab.py](../labs/VLAM_CH13_lab.py) |
| 14 | 14.10 | 572 | [VLAM_CH14_lab.py](../labs/VLAM_CH14_lab.py) |
| 15 | 15.14 | 644 | [VLAM_CH15_lab.py](../labs/VLAM_CH15_lab.py) |
| 16 | 16.10 | 683 | [VLAM_CH16_lab.py](../labs/VLAM_CH16_lab.py) |
| 17 | 17.8 | 725 | [VLAM_CH17_lab.py](../labs/VLAM_CH17_lab.py) |
| 18 | 18.8 | 765 | [VLAM_CH18_lab.py](../labs/VLAM_CH18_lab.py) |

## 14장 동시 승인과 재연결

[웹 실습](https://jaeyong-planner.github.io/vlam-service-labs/)에서 CH 14를 선택하세요. 승인 토큰의 유효 시간은 60초입니다. 시간은 가상으로 진행되므로 60초 동안 기다릴 필요가 없습니다.

| 실습 조건 | 승인 건수 | 확인할 결과 |
|---|---:|---|
| 45초 후 재연결 | 1 | 동시 요청 중 한 건만 승인합니다. 같은 토큰을 다시 쓰면 거절합니다. |
| 정확히 60초 후 | 0 | 만료 시각부터 승인할 수 없습니다. |
| 90초 후 | 0 | 연결이 복구돼도 만료된 승인은 되살아나지 않습니다. |
| 웹에서 장애 주입 | 2 | 두 요청이 미소비 상태를 먼저 읽고 따로 승인하는 실패 사례를 보여 줍니다. 초기화하면 정상 조건으로 돌아옵니다. |

웹의 HTTP 상태는 모의 결과입니다. Python은 임시 SQLite DB에 독립된 연결 두 개를 열고 동시 요청을 보냅니다. 각 요청은 `BEGIN IMMEDIATE`로 쓰기 트랜잭션을 시작하고, 유효하며 아직 소비하지 않은 토큰만 갱신합니다. 관측 시각 102초에서 도착이 늦은 세 번째 이벤트도 제외합니다.

구판에서는 DB 연결이 열린 채 임시 폴더를 정리해 정상 출력 뒤 `WinError 32`가 발생했습니다. 트랜잭션 종료만으로는 파일이 닫히지 않습니다. 이제 성공과 예외 경로에서 모든 연결을 닫은 뒤 폴더를 정리합니다.

## 16장 에너지 계산

0분은 측정 시작점입니다. 5분마다 150건씩 6구간을 합하면 900건입니다. 예제의 평균 전력 33.7W로 30분 동안 16.85Wh를 사용하므로 효율은 53.4건/Wh입니다. 같은 전력이 8시간 유지된다고 가정하면 269.6Wh입니다. 웹은 VRAM에 따라 전력을 추정해 8시간을 곱합니다. Python은 30분 표본을 적분하므로 전력량이 다를 수 있습니다. 두 경로 모두 VRAM 5,406MiB 초과 또는 GPU 온도 85°C 이상이면 경보를 표시합니다. Python 배터리 예제는 35건/Wh 미만도 점검합니다.

## 부록 C.8과 파일 선택

821~822쪽의 Windows 제품 실습은 독자 자료실 02번 ZIP을 사용합니다. 이 저장소에는 장별 예제와 심화 모듈이 있습니다. `product_starter`와 그 의존성은 ZIP에 들어 있습니다. 두 폴더의 `requirements.txt`를 서로 덮어쓰지 마세요. 교재의 Drive 워크북과 ZIP은 별도 배포본입니다. Windows 수정본은 [저장소 워크북](../VLAM_전18장_구글코랩_실습워크북.ipynb) 또는 웹에서 내려받으세요.

## 검증 방법

[설치 안내](../README.md)를 따라 가상환경을 만든 뒤 저장소 최상위에서 실행하세요.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -B -X utf8 -m unittest discover -s tests -v
& $py -B -X utf8 tools/sync_labs.py --check
```

장별 소스 수정 후에는 `tools/sync_labs.py`를 옵션 없이 실행해 워크북과 웹 다운로드를 갱신합니다. 한글과 공백이 있는 경로에서 18개 스크립트와 각각의 워크북 셀 출력이 일치하고 임시 파일이 남지 않아야 합니다. 14장의 음수 입력 거절, 만료 경계, 동시 소비, 예외 후 정리도 검사합니다.

### 판본 대조 기록

- 프로젝트 `vlam-service-labs` · 2026-12-13 · Windows 회귀 검증
- 기준 버전 `ae823f1`과 895쪽 통합본, EPUB, 편집용 Markdown의 18개 실습 안내를 대조했습니다. 장별 제목, 절 번호, 장 번호, 파일 경로와 공개 저장소 주소를 확인했습니다. 본문의 모든 예제와 실습이 줄 단위로 같다는 의미는 아닙니다.
- Windows Python 3.12에서 스크립트와 워크북 셀 출력 대조를 통과했습니다. Chrome에서 로컬 파일과 HTTP 서버를 각각 1440px와 375px로 열어 정상·장애 판정, 다운로드, 초기화, 만료 시점과 가로 넘침을 검사했습니다.
