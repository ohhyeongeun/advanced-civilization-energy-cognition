# 기존 참고문헌 13개와 실증자료 접근성 감사

검증일: **2026-12-28 (Asia/Seoul)**. 대상: `studies/cognitive-evolution/PAPER.md` v0.1.0의 참고문헌 [1]–[13].

추가된 문헌까지 포함한 기계판독용 서지 기록은 [reference_audit.json](../data/reference_audit.json)에 있다. 기존 13개와 추가 학술지 문헌 6개의 Crossref 조회가 모두 HTTP 200이었으며, arXiv 프리프린트 2개는 공식 arXiv 기록으로 별도 확인했다. arXiv의 DataCite 발급 DOI는 Crossref 검증으로 표시하지 않았다. Shields 등의 `10.1016/j.psyneuen.2023.106942`는 DOI 문자열에 2023이 들어가지만 등록 출판연도는 **2024년**이다.

## 판정 요약

13개 DOI 모두 Crossref의 공식 `https://api.crossref.org/works/{DOI}` 조회에서 HTTP 200을 반환했다. 등록 제목, 출판연도, 학술지는 원고와 일치했다. 이 점검에서 실존하지 않는 참고문헌은 발견하지 않았다. Crossref의 온라인 출판일과 권·호 발행일은 일부 다르므로 연도 및 서지정보를 구분해 대조했다.

**논문의 실존, 주장에 대한 적절한 인용, 데이터의 공개, 파일의 다운로드, 분석의 재현은 서로 다른 판정이다.** 서지정보가 일치한다고 연구 결과가 독립 재현된 것은 아니다. 아래 감사는 원고에서 사용한 주장 및 자료 접근 경로를 확인하는 작업이다. 모든 연구의 개체별 원자료나 전체 분석을 재현하지 않았다. Crossref의 `update-to` 필드는 모두 비어 있었으나, 이를 모든 정정·철회 여부를 완전히 확인한 결과로 해석해서는 안 된다.

## 서지정보·주장·자료 접근성

각 행의 DOI 링크는 검증한 문헌의 영구 식별자다. “원자료 미확인”은 공개 데이터가 없다는 단정이 아니라 이번 점검에서 직접 확보하지 않았다는 뜻이다.

| 번호 | 문헌 및 DOI | 실제 확인한 범위와 원고의 주장 | 자료 접근성과 이번 판정 |
|---|---|---|---|
| 1 | Emery & Clayton (2004), *The Mentality of Crows*, Science. [10.1126/science.1098410](https://doi.org/10.1126/science.1098410) | Crossref 서지정보와 [PubMed 초록](https://pubmed.ncbi.nlm.nih.gov/15591194/)을 대조했다. 까마귀과와 유인원의 도구 사용·사회인지 등을 종합한 **리뷰**다. | 독립적인 신규 종간 실험 데이터셋으로 취급할 수 없다. 원자료 다운로드 미확인. |
| 2 | Olkowicz et al. (2016), *Birds have primate-like numbers of neurons in the forebrain*, PNAS. [10.1073/pnas.1517131113](https://doi.org/10.1073/pnas.1517131113) | Crossref 및 [PMC 공개 원문](https://pmc.ncbi.nlm.nih.gov/articles/PMC4932926/)의 Methods·Table S1을 확인했다. **28종, 73개체**라는 표본과 신경세포 계수 연구가 일치한다. | Table S1은 종별 요약값이다. 보충파일 `pnas.1517131113.sd01.xlsx`, `sd02.xlsx`, `sd03.docx`의 존재를 공식 PMC 목록에서 확인했다. 이 감사에서는 XLSX 바이트와 개체별 레코드를 검증하지 않았다. 세포 수를 지능·의식의 직접 척도로 해석할 수 없다. |
| 3 | Reiss & Marino (2001), *Mirror self-recognition in the bottlenose dolphin*, PNAS. [10.1073/pnas.101086398](https://doi.org/10.1073/pnas.101086398) | Crossref 및 [PubMed 초록·그림 설명](https://pubmed.ncbi.nlm.nih.gov/11331768/)을 확인했다. **돌고래 2개체**에서 표시된 신체 부위를 거울로 확인하는 행동을 보고한다. | 공개 원문 연결은 [PMC33317](https://pmc.ncbi.nlm.nih.gov/articles/PMC33317/)이다. 이번 감사에서 행동별 원자료를 다운로드하거나 채점하지 않았다. 광범위한 인간형 자기개념을 측정한 결과는 아니다. |
| 4 | Plotnik, de Waal & Reiss (2006), *Self-recognition in an Asian elephant*, PNAS. [10.1073/pnas.0608062103](https://doi.org/10.1073/pnas.0608062103) | Crossref 및 [PubMed 초록](https://pubmed.ncbi.nlm.nih.gov/17075063/)에서 아시아코끼리 **3개체**에 대한 거울·표식 실험을 확인했다. | [공개 원문](https://pmc.ncbi.nlm.nih.gov/articles/PMC1636577/)과 보충영상이 존재한다. 원자료 재채점 미수행. 표본 전체가 동일한 검사 결과를 얻었다고 일반화하지 않는다. |
| 5 | Swift & Marzluff (2015), *Wild American crows gather around their dead to learn about danger*, Animal Behaviour. [10.1016/j.anbehav.2015.08.021](https://doi.org/10.1016/j.anbehav.2015.08.021) | Crossref 및 [출판사 초록·하이라이트](https://www.sciencedirect.com/science/article/pii/S0003347215003188)를 대조했다. 죽은 동종 개체 주변 위험 학습과 먹이 접근 행동이 연구 대상이다. | 저자·연도·주장이 일치한다. 행 단위 원자료 저장소는 이번 점검에서 확인하지 못했다. 죽음의 비가역성 이해·장례 신념을 입증한 연구로 바꾸어 인용하지 않는다. |
| 6 | Herculano-Houzel (2011), *Scaling of Brain Metabolism with a Fixed Energy Budget per Neuron*, PLOS ONE. [10.1371/journal.pone.0017514](https://doi.org/10.1371/journal.pone.0017514) | Crossref, [출판사 전체 본문](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0017514), JATS XML 표를 확인했다. **설치류 3종·영장류 3종**, 각성·비마취 성체의 종별 대사율을 사용한다. | **출판사 XML HTTP 200 및 Table 1 실제 수치 파싱 확인.** CC BY 원문이다. 종별 집계와 서로 다른 연구에서 모은 값이며 동일 개체의 신경수·대사율 쌍 관측은 아니다. 자세한 경로는 아래 참조. |
| 7 | Herculano-Houzel (2012), *The remarkable, yet not extraordinary, human brain as a scaled-up primate brain and its associated cost*, PNAS. [10.1073/pnas.1201895109](https://doi.org/10.1073/pnas.1201895109) | Crossref 및 [PubMed 초록·문헌유형](https://pubmed.ncbi.nlm.nih.gov/22723358/)에서 **리뷰**임을 확인했다. 인간 뇌 신경수·대사 비용의 영장류 스케일링을 종합한다. | [PMC3386878](https://pmc.ncbi.nlm.nih.gov/articles/PMC3386878/) 원문 연결을 확인했다. [6]과 독립적인 신규 표본으로 중복 집계하지 않는다. 별도의 신규 데이터셋 다운로드 미확인. |
| 8 | Isler & van Schaik (2009), *The Expensive Brain*, Journal of Human Evolution. [10.1016/j.jhevol.2009.04.009](https://doi.org/10.1016/j.jhevol.2009.04.009) | Crossref 및 [PubMed 초록](https://pubmed.ncbi.nlm.nih.gov/19732937/)을 확인했다. 총 에너지 공급 증가 또는 다른 기능으로의 배분 감소를 포함하는 틀과 포유류 비교분석이다. | [출판사 페이지](https://www.sciencedirect.com/science/article/pii/S0047248409001286)에 보충자료 언급이 있으나 이번 감사에서 해당 바이트·변수표는 확보하지 않았다. 단순한 뇌–장 일대일 교환 법칙으로 해석하지 않는다. |
| 9 | Navarrete, van Schaik & Isler (2011), *Energetics and the evolution of human brain size*, Nature. [10.1038/nature10629](https://doi.org/10.1038/nature10629) | Crossref 및 [출판사 초록](https://www.nature.com/articles/nature10629)에서 **100종 포유류, 영장류 23종**, 제지방량 통제 후 뇌와 소화기관 질량의 음의 상관을 찾지 못했다는 서술을 확인했다. | 출판사에 Supplementary Tables 1–11을 포함한 자료가 표시된다. 파일 자체를 다운로드·재분석하지 않았다. 특정 분석의 귀무 결과를 모든 에너지 제약의 부정으로 확장하지 않는다. |
| 10 | Mesoudi & Thornton (2018), *What is cumulative cultural evolution?*, Proceedings B. [10.1098/rspb.2018.0712](https://doi.org/10.1098/rspb.2018.0712) | Crossref 및 [PubMed 초록·리뷰 분류](https://pubmed.ncbi.nlm.nih.gov/29899071/)를 확인했다. 누적문화의 핵심·확장 기준을 구별한다. | [PMC6015846](https://pmc.ncbi.nlm.nih.gov/articles/PMC6015846/)에 [보충자료 DOI](https://doi.org/10.6084/m9.figshare.c.4116527)가 있다. 이 개념 리뷰 자체를 독립 실험 효과크기로 사용하지 않는다. |
| 11 | Flesher et al. (2021), *A brain-computer interface that evokes tactile sensations improves robotic arm control*, Science. [10.1126/science.abd0380](https://doi.org/10.1126/science.abd0380) | Crossref 및 [PubMed 초록·그림 설명](https://pubmed.ncbi.nlm.nih.gov/34016775/)에서 **사지마비 참가자 1명**, 로봇 팔 과제의 중앙 수행시간 **20.9초 → 10.2초**를 확인했다. | [PMC8715714](https://pmc.ncbi.nlm.nih.gov/articles/PMC8715714/) 원문 연결은 있다. 원자료 재계산은 수행하지 않았다. 집단 평균 효과, 일반적 인간 능력 향상 또는 의식 업로드의 증거가 아니다. |
| 12 | Willett et al. (2023), *A high-performance speech neuroprosthesis*, Nature. [10.1038/s41586-023-06377-x](https://doi.org/10.1038/s41586-023-06377-x) | Crossref와 [출판사 Data/Code availability](https://www.nature.com/articles/s41586-023-06377-x)를 대조했다. 공개 신경데이터와 오프라인 RNN 디코딩 구현을 명시한다. | [Dryad 10.5061/dryad.x69p8czpq](https://datadryad.org/dataset/doi:10.5061/dryad.x69p8czpq)에서 파일명·크기·버전 변경사항을 확인했고 [저자 코드](https://github.com/fwillett/speechBCI)가 연결되어 있다. 전체 다운로드·훈련·성능 재현은 수행하지 않았다. |
| 13 | Ienca & Andorno (2017), *Towards new human rights in the age of neuroscience and neurotechnology*, Life Sciences, Society and Policy. [10.1186/s40504-017-0050-1](https://doi.org/10.1186/s40504-017-0050-1) | Crossref, [PubMed 초록](https://pubmed.ncbi.nlm.nih.gov/28444626/), [출판사 본문](https://link.springer.com/article/10.1186/s40504-017-0050-1)을 대조했다. 신경기술 관련 권리의 규범적 논증이다. | CC BY 4.0 공개 원문이다. 실증 효과를 측정한 실험이나 현재 모든 관할권에 적용되는 확정 법률로 취급하지 않는다. |

## 실제 계산에 사용할 수 있는 최소 데이터

[6]의 [출판사 JATS XML](https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0017514&type=manuscript)을 Python 표준 라이브러리로 요청하여 HTTP 200, `text/xml` 응답과 `<table-wrap id="pone-0017514-t001">`의 숫자를 확인했다. 아래 값은 Table 1의 **whole brain** 부분만 그대로 옮긴 교차검증용 자료다. 독립 표본 6개체라는 의미가 아니며 분석 단위는 종이다. 뇌 질량의 단위는 g, 마지막 열은 신경세포 수다.

| 원문 종 표기 | 뇌 질량 (g) | 포도당 사용 (µmol/g/min) | 총 포도당 사용 (µmol/min) | 신경세포 수 |
|---|---:|---:|---:|---:|
| mouse | 0.416 | 0.89 | 0.370 | 70.89 × 10^6 |
| rat | 1.802 | 0.68 | 1.225 | 200.13 × 10^6 |
| squirrel | 5.548 | 0.60 | 3.329 | 472.44 × 10^6 |
| monkey | 87.346 | 0.36 | 31.444 | 6.38 × 10^9 |
| baboon | 148.80 | 0.44 | 65.472 | 10.91 × 10^9 |
| human | 1508.91 | 0.31 | 467.762 | 86.06 × 10^9 |

총 포도당 사용량은 질량과 질량당 대사율의 곱에서 계산되었으므로 두 값의 독립 측정으로 취급하지 않는다. 표의 반올림을 보존하고, 재계산 결과와의 차이를 숨기지 않는다. 뇌 전체의 신경세포당 비율에는 신경세포를 지지하는 다른 세포의 대사도 포함된다. 피질·소뇌 부분은 각각 5종으로, 위 6종 전체와 같은 관측 수가 아니다. Table 3·4는 저자의 **추정·예측값**이므로 Table 1의 경험적 종별 집계와 혼합하지 않는다. 회귀 재계산이 성공해도 기존 인지 투자 목적함수의 인과적·진화적 타당성이 검증되는 것은 아니다.

원문 권리는 Suzana Herculano-Houzel에게 있으며 출판사에 Creative Commons Attribution License가 명시되어 있다. 수록 자료를 재사용할 때는 저자, 연도, 논문 DOI, 표 번호, 변환 내용을 남기고 저장소 코드의 Apache-2.0와 구분한다.

## 공개 BCI 데이터의 구현 가능성과 범위

[12]의 공식 Dryad 페이지에는 2023-09-01 파일 묶음이 **80.44 GB**로 표시된다. `competitionData.tar.gz`, `derived.tar.gz`, `diagnosticBlocks.tar.gz`, `sentences.tar.gz`, `tuningTasks.tar.gz` 및 언어모델 파일이 실제 목록에 있다. 파일 형식은 MATLAB `.mat`이며 Python `scipy.io.loadmat` 사용도 안내한다. 페이지는 다운로드에 로그인이 필요하다는 안내를 표시하므로 “누구나 이 환경에서 바로 받았다”고 쓰지 않는다.

해당 페이지의 최신 배포 README는 잘못된 train/test 분할 및 한 세션의 데이터 중복을 수정했다고 명시한다. 후속 재현 시 반드시 버전을 고정하고 제공된 분할을 점검해야 한다. 논문 Data availability의 10,850문장과 데이터 저장소 설명의 12,100문장은 공개 범위·버전의 설명이 다르므로 무비판적으로 하나의 표본 수로 합치지 않는다. 여기서 확인한 것은 **실제 데이터와 코드가 존재한다는 사실 및 재현 경로**이며, 임상 장치 재구현·RNN 재훈련·논문 수치 재현 완료를 뜻하지 않는다.

## 원고에 적용할 해석 기준

- 기존 참고문헌의 DOI·제목을 교체해야 할 근거는 이번 감사에서 발견하지 못했다.
- [1], [7], [10]의 리뷰와 [13]의 규범 논증을 원실험들과 구별한다. 문헌 수를 독립 실험 수로 세지 않는다.
- “28종”, “100종 중 영장류 23종”, “20.9초에서 10.2초”는 각 출처에서 확인되었으나 서로 다른 측정 대상·단위·표본을 가리킨다.
- 데이터를 받아 회귀나 표 재생성을 실행한 결과만 “재분석”으로 부른다. 링크·파일목록 확인은 “자료 실존·접근 경로 확인”으로 표현한다.
- 공개 표의 재계산, 임상 과제의 제한된 성공, AI의 기능적 행동 연구를 인간성·의식·주관적 감정의 존재 증명으로 확장하지 않는다.

이 문서는 AI 지원 문헌·자료 감사다. 체계적 문헌고찰, 독립 동료심사, 모든 원자료의 진위 감사 또는 연구부정행위 검증을 대신하지 않는다.
