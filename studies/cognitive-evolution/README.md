# Cognitive evolution, state and task allocation · v0.3.0

**에너지 제약, 단기 상태 및 사회적 평가를 구분한 인지 진화 모형**  
공개 뇌 대사·급성 스트레스 자료의 재분석과 인간 예외주의의 재검토

[논문 원문 / English abstract](PAPER.md) · [PDF](PAPER.pdf) ·
[실제 구현·검증 범위](IMPLEMENTATION.md) · [참고문헌 감사](reports/original-reference-audit.md)

## Lean 검증과 실행가능성

**Lean 4.19.0에서 이름 있는 정리·보조정리 97개를 검사했다.** 새 연구 모형 75개와
상위 에너지 모형 22개이며, 보조 선언을 포함한 143개 선언의 전이 공리 의존성 감사도
통과했다. 허용한 공리는 `propext`, `Classical.choice`, `Quot.sound`뿐이다.
정확한 실수 모형의 증명이며 인간의 인지 기제·AI 의식·가상 에너지 기술 또는
Python 부동소수점 실행 전체의 정확성을 검증한 결과는 아니다.

| 이번 추가 검사 | 실제 결과 |
|---|---|
| 투자·배분·처리량 정리 | 최적성·유일성·KKT·상한·회계 항등식·식별 한계 |
| 독립 SLSQP 비교 | 48/48건 통과, 최대 목적함수 차이 약 2.67e-12 |
| 범위가 큰 수치 입력 | 조기 종료와 목적함수 상쇄 문제 수정, 두 회귀 검사 추가 |
| 계산 시간 | 512과제 배분의 중앙값 2.8041 ms, 해당 환경 31회 측정 |
| 실제 CPU 작업 시연 | 65,461회 정렬·파싱, 별도 보정값으로 새 구간 예측, 오차 공개 |
| 에너지 | 실제 J를 측정하지 않았으며 성공/J도 산출하지 않음 |

[Lean 프로젝트](formal/README.md) · [형식 검증 기록](reports/formal-validation.json) ·
[수치·속도 기록](reports/practical-validation.json) · [CPU 시연 기록](reports/task-replay.json) ·
[실행가능성 검토](reports/feasibility-review.md) · [구현 수정 기록](reports/implementation-bugfix.md)

이 연구는 상위 저장소의 인지자원 모형을 발전시킨 **동료심사 전 작업 원고**다.
장기 능력, 현재의 과제 배분, 관찰 수행, 사회적 평가를 구분한다.
기존 13개 참고문헌의 실존을 확인하고, 두 공개 자료를 실제로 받아 계산했다.
원고에는 총 20개 참고문헌이 있으며 2026년 AI 논문 두 편은 프리프린트로 표시한다.

## 이번 버전에서 확인한 결과

| 분석 | 실제 결과 | 해석 범위 |
|---|---|---|
| 뇌 대사 표 재현 | 16행 추출 중 전체 뇌 6종; 질량 지수 0.872847, 신경수 지수 0.988288 | 출판값 0.873, 0.988의 계산 재현; 지능·의식 측정이 아님 |
| 스트레스 독립 재분석 | 155명 요약자료; 오류 후 지연 차이 산술평균 +100.27 ms, 20% 절사평균 +58.31 ms | 방법·추정 대상에 민감; 원래 Bayesian 모형을 재실행한 결과가 아님 |
| 배분 모형 | 8개 합성 시나리오, 16개 과제별 행 | 오목 최적화와 시간당 처리량 구현; 실제 인간 자료로 계수를 추정하지 않음 |

[뇌 대사 결과](reports/brain-results.json) · [스트레스 결과와 한계](reports/stress-reanalysis.md) ·
[실행 검증 기록](reports/validation.json) · [자료 명세·라이선스](data/README.md)

![Published species aggregates](figures/brain-scaling.png)

## 재현

### 전체 실행: 실제 원자료 확보 포함

Python 3.12를 사용한다. 원래 두 설명용 모형은 Python 3.10+ 표준 라이브러리만으로도
실행할 수 있지만, 자료 분석에는 아래 고정된 의존성이 필요하다.

~~~bash
cd studies/cognitive-evolution
python -m pip install -r requirements.txt
python reproduce.py --fetch
~~~

이 명령은 고정된 공개 파일 세 개를 내려받아 크기·SHA-256을 검증하고, 뇌 대사 표를
다시 추출하며, 두 자료의 분석·그림·합성 시나리오·테스트 결과를 생성한다.
다운로드 합계는 227,615 bytes이며 대용량 BCI·메타분석 자료는 포함하지 않는다.
원래 R 스크립트는 검토용으로만 확보하고 실행하지 않는다.
검증한 실행환경은 Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0,
pandas 2.2.3, Matplotlib 3.10.8이다.

### 외부 자료를 받지 않는 실행

~~~bash
python reproduce.py
~~~

저장소에 포함한 CC BY 표 추출본으로 뇌 대사를 다시 계산한다. 이미 검증된 스트레스
원본 파일이 로컬에 있으면 재분석하고, 없으면 스트레스 계산과 원자료 검사 한 개를
건너뛴 사실을 출력한다. 이 경우 저장된 스트레스 결과를 새로 계산했다고 표시하지 않는다.

### 개별 실행

~~~bash
python model.py > results.csv
python allocation_model.py > simulation_results.csv
python fetch_data.py --dataset brain
python brain_analysis.py --extract
python fetch_data.py --dataset stress
python stress_analysis.py
python -m unittest discover -s . -p 'test_*.py' -v
~~~

전체 원자료를 확보한 이번 실행에서 연구 폴더의 33개와 상위 저장소의 4개,
**총 37개 테스트가 통과했고 건너뛴 검사는 없었다**. 수학 조건·자료 단위·해시·표본
계수·결측·효과 방향·다중비교를 검사한다. 테스트 통과는 주관적 경험·진화 가설의
실증이나 동료심사를 뜻하지 않는다.

### Lean 형식 검증

Elan 설치 후 저장소 전체에서 다음을 실행한다. 고정된 Mathlib와 전이 의존성은
`formal/lake-manifest.json`에 있다.

~~~bash
cd formal
lake exe cache get Mathlib.Analysis.SpecialFunctions.Log.Basic Mathlib.Tactic Mathlib.Algebra.BigOperators.Fin
lake build
cd ..
python verify_formal.py
~~~

이 명령은 증명 소스를 새로 검사하고, 미완성 증명·임의 공리·표준 목록 밖의
전이 공리 의존성을 실패로 처리한다. 원고의 정리와 가정 대응은 `formal/README.md`에 있다.

### 실제 수치 비교와 비인간 실행 시연

~~~bash
python practical_validation.py
python task_replay.py
~~~

입력은 고정되지만 실행 시간·작업 수는 실제 측정이므로 재실행 때 달라진다.
시연의 보정 처리율과 성공률은 검증 구간보다 앞선 별도 구간에서 얻는다.
같은 블록의 시간·시도·성공으로 산출한 항등식과 예측 검증을 구분한다.

## 파일 구조

| 파일·폴더 | 내용 |
|---|---|
| PAPER.md, PAPER.pdf | 한국어 원고와 영어 초록 |
| model.py, results.csv | 기존 투자·분포 중첩의 60개 설명용 계산 |
| allocation_model.py, simulation_results.csv | 시간 배분 최적화 및 합성 시나리오 |
| fetch_data.py, data/sources.json | 원본 다운로드·버전·크기·해시·권리 기록 |
| brain_analysis.py, data/processed/ | 출판 표 추출과 회귀 |
| stress_analysis.py | 공개 참가자별 요약자료의 새 집단 비교 |
| reports/ | 감사·통계·개념 확장·실행 검증 기록 |
| figures/ | 실제 자료에서 생성한 두 분석 그림 |
| reproduce.py, test_*.py | 실행 절차 및 수학·자료 검증 |
| formal/, verify_formal.py | 고정 Lean 프로젝트·97개 정리·공리 감사 |
| practical_validation.py | 독립 최적화 비교·수치 잔차·실행 속도 측정 |
| task_replay.py | 실제 CPU 작업의 별도 보정·노출시간 기록·예측 오차 |

## PDF 빌드

Pandoc, Tectonic, DejaVu Serif 및 Noto Serif CJK KR 폰트가 설치된 환경에서:

~~~bash
bash build_paper.sh
~~~

완전한 XeLaTeX 설치가 있는 환경에서는 `PAPER_PDF_ENGINE=xelatex bash build_paper.sh`도 사용할 수 있다.

## 연구·권리 선언

새 인간·동물 실험은 수행하지 않았다. 원 대화와 참여자 식별자는 공개하지 않는다.
이번 통계분석은 탐색적이고 사전등록되지 않았다. 원래 스트레스 논문의 Bayesian
분석, 시행 전처리, BCI 장치·학습, AI 활성화 개입의 독립 재현은 수행하지 않았다.
AI의 기능적 정서·내성은 주관적 경험 및 도덕적 지위와 구분한다.

직접 작성한 코드·글은 [Apache-2.0](../../LICENSE)이며 인용 자료의 권리는 각 출처에 있다.
CC BY 숫자 표에는 원저자·DOI를 명시했고, 재배포 라이선스가 확인되지 않은 OSF
참가자별 자료와 R 코드는 Git에서 제외한다. 데이터는 원출처에서 다시 받을 수 있다.
인간 저자의 최종 기여·책임 표기와 독립 전문가 검토는 확정되지 않았다.

GitHub Actions의 `Cognitive evolution verification`은 연구 파일 변경 시 Lean 검사와
공개 자료 재현·수치 검사를 별도 작업으로 실행한다. 각 실행의 새 JSON 기록을
워크플로 아티팩트에 저장한다. 저장소에 있는 실행 기록과 향후 CI 결과는 각각의
실행 환경·커밋에서 해석해야 한다.

