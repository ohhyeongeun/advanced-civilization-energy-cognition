# 에너지 제약하의 지능 진화와 인간 예외주의의 재검토
## 생물학적 인지에서 인공 초지능으로의 전환에 관한 이론적 연구

**Evolution of Intelligence under Energy Constraints and the Reassessment of Human Exceptionalism: From Biological Cognition to Artificial Superintelligence**

**버전:** 0.1.0 · 2026-12-28  
**연구 유형:** 서술적 문헌 검토, 수리적 사고실험 및 규범적 논증  
**상태:** 동료심사 전 작업 원고(working paper). 저자·기여자 표기 확정 및 연구자 검토 필요.  
**키워드:** 비교인지, 수렴진화, 뇌 에너지, 누적문화, 인지자원, 신경권, 인공 초지능

### 초록

인간의 인지적 독특성은 비인간 동물과의 질적 단절, 양적 능력 차이, 그리고 문화적·기술적 누적 효과 중 어느 것으로 설명할 수 있는가? 본 연구는 비교인지과학의 실증 문헌을 검토하고, 인지능력을 단일 순위 대신 영역별 확률분포로 표현하며, 에너지 비용과 적응적 편익의 균형을 설명하는 오목 최적화 모형을 제안한다. 정규분포 예시에서는 두 집단의 평균이 두 표준편차만큼 떨어져 있어도 분포 중첩계수가 약 0.317임을 보인다. 이는 실제 종의 측정값이 아니라 평균 차이와 분포 중첩이 양립할 수 있음을 설명하는 계산이다. 비용이 증가하고 편익이 체감하는 조건에서는 유한한 인지 투자 최적점이 존재한다. 그러나 이러한 결과는 인간의 진화가 종료되었거나 생물학적 지능이 절대 상한에 도달했다는 결론을 함의하지 않는다. 집단의 누적문화와 외부 계산 자원을 별도로 고려하고, 인공 시스템의 성능 향상과 자율성·의식·도덕적 지위를 구별한다. 마지막으로 양방향 뇌-컴퓨터 인터페이스의 제한된 실증 사례를 바탕으로 정신적 사생활, 철회 가능한 동의 및 자율성의 보존을 논의한다. 모든 모형 입력은 설명용이며, 새로운 동물·인간 실험이나 종간 지능 순위의 추정을 수행하지 않았다.

### Abstract

This working paper asks whether human cognitive distinctiveness is best understood through discontinuity, quantitative differences across cognitive domains, or cumulative cultural and technological processes. A narrative review of comparative cognition motivates a domain-specific distributional representation rather than a universal intelligence ranking. An illustrative concave optimization model relates cognitive investment to diminishing adaptive benefits and increasing resource costs. Under equal-variance Gaussian assumptions, a two-standard-deviation mean difference yields an overlap coefficient of approximately 0.317; this is a mathematical illustration, not an estimate for any species. The model admits a finite optimum under specified assumptions, without implying that human evolution has ended. We distinguish individual cognition from collective cultural accumulation and externally supplied computation, and separate AI capability from consciousness, autonomy and moral standing. Evidence from bidirectional brain–computer interfaces motivates safeguards for mental privacy, meaningful consent and revocability. The manuscript is a theoretical synthesis, not a systematic review or empirical validation of cross-species cognitive overlap.

## 1. 서론: 연구 문제와 범위

인간이 동물계에 속한다는 생물학적 사실은 인간의 언어, 제도, 수학, 과학 및 기술의 특수성을 부정하지 않는다. 반대로 그러한 성취가 인간에게 모든 인지 영역에서 절대적 우위를 부여하거나 다른 존재의 도덕적 가치를 낮춘다는 결론도 자동으로 도출되지 않는다. 본 연구는 세 가지 명제를 분리한다.

1. **연속성 명제:** 일부 인지 구성요소는 여러 계통에서 나타나며, 비교 가능한 과제에서는 분포가 중첩될 수 있다.
2. **제약 명제:** 인지 투자에 드는 비용과 적응적 편익이 주어진 환경에서 투자량을 제한할 수 있다.
3. **규범적 독립성 명제:** 인지 수행의 차이만으로 타자의 권리나 자율성 박탈을 정당화할 수 없다.

첫 두 명제는 조건을 명시하면 경험적으로 검토할 수 있다. 세 번째는 추가적인 윤리적 전제를 요구하는 규범 명제다. 여기서 인간 예외주의는 인간에게 독특한 능력이 있다는 약한 주장과, 인간이 모든 인지 차원에서 질적으로 단절되어 있다는 강한 주장, 그리고 인간만이 도덕적 고려를 받을 수 있다는 규범적 주장으로 구분한다. 약한 주장에 대한 근거가 나머지 두 주장을 증명하지는 않는다.

본 연구의 출발점은 비공개 대화에서 제기된 비교인지·진화적 비용·인공 지능·자율성의 문제들이다. 대화는 실증자료나 연구 참여자 데이터로 사용하지 않았으며 원문, 발화자 식별자, 직접 인용 및 개인 정보는 공개하지 않는다. 기여자 동의와 저자 자격은 별도로 확인해야 한다.

## 2. 연구 방법과 근거 수준

문헌은 비교인지, 뇌 대사와 진화, 누적문화, BCI, 신경윤리라는 주제별로 선정한 동료심사 논문이다. DOI와 서지정보를 확인하고 초록 및 접근 가능한 원문을 대조했다. 체계적 문헌고찰을 위한 사전등록, 완전한 검색식, 이중 심사, 출판편향 검정은 수행하지 않았다. 따라서 문헌의 범위는 예시적이며 메타분석의 효과크기를 제시하지 않는다.

| 구분 | 의미 | 본 연구의 예 |
|---|---|---|
| E: 경험적 관찰 | 출판된 관찰 또는 실험 | 조류의 신경세포 수, BCI 과제 수행 시간 |
| M: 모형 결과 | 가정으로부터 도출된 수학적 결과 | 정규분포 중첩, 유한 투자 최적점 |
| H: 가설 | 경험적 검증이 필요한 주장 | 특정 인지 과제의 종간 분포 중첩 |
| S: 시나리오 | 미래 가능성을 탐색하는 조건부 서술 | 고대역폭 신경 인터페이스, 초지능 |
| N: 규범적 제안 | 가치 전제를 포함한 권고 | 철회 가능한 동의, 정신적 사생활 |

## 3. 비교인지과학: 단일 서열에서 다차원 프로파일로

### 3.1 수렴진화와 신경 구조

Emery와 Clayton [1]은 까마귀과 조류와 유인원에서 나타나는 복잡한 인지능력을 비교하고, 유사한 생태·사회 문제에 대한 수렴진화 가능성을 논의했다. Olkowicz 등 [2]은 28종 조류의 뇌 세포 구성을 분석하여 조류의 높은 신경세포 밀도와 일부 조류의 영장류에 견줄 수 있는 전뇌 신경세포 수를 보고했다. 이는 뇌 질량만으로 종간 인지능력을 비교하는 접근의 한계를 드러낸다. 그러나 신경세포 수는 과제 수행, 의식 또는 일반지능과 일대일로 대응하지 않는다.

돌고래 [3]와 아시아코끼리 [4]의 거울 자기인식 연구는 일부 비인간 동물에서 자기 관련 처리 능력의 증거를 제시한다. 거울 검사 통과는 인간과 동일한 자기 개념이나 형이상학적 성찰을 증명하지 않는다. 검사 실패도 감각·동기·운동 차이 때문에 자기인식의 부재를 단정할 근거가 되지 않는다.

Swift와 Marzluff [5]는 미국까마귀가 죽은 동종 개체와 관련된 위험 정보를 학습할 수 있음을 실험적으로 보였다. 이 관찰은 위험 학습을 지지하지만 사후세계 신념, 인간과 같은 장례 의례 또는 죽음의 보편적·비가역적 개념에 대한 직접 증거가 아니다. 후자의 주장에는 대안 설명을 배제하는 독립 과제가 필요하다.

### 3.2 인지능력의 측정 모형

종 또는 시스템 $s$의 개체 $i$에 대한 잠재 인지 벡터를 다음과 같이 정의한다.

$$\mathbf z_{si}=(z_{si,1},\ldots,z_{si,D}).$$

영역 $d$는 공간기억, 도구 사용, 사회학습, 인과 추론, 추상 규칙 전이 등으로 정의할 수 있다. 관측 과제 점수 $Y_{sijt}$는 잠재능력 외에도 과제 난도, 감각·운동 접근성, 동기, 학습 이력과 실험기관의 영향을 받는다. 이진 과제의 예는 다음과 같다.

$$\Pr(Y_{sijt}=1)=\operatorname{logit}^{-1}(a_j z_{si,d(j)}-b_j+\boldsymbol\beta^\top\mathbf m_{sijt}+u_t).$$

$a_j>0$는 문항 변별도, $b_j$는 난도, $\mathbf m$은 측정 공변량, $u_t$는 기관 효과다. 종별 문항 기능 차이(DIF)가 존재하면 공통 문항 모형의 가정이 깨질 수 있으므로, 앵커 과제의 측정 불변성을 검토하고 필요하면 종별 문항 모수를 사용해야 한다. 서로 다른 영역을 임의의 가중치로 합산하여 보편적인 지능 배수로 해석하지 않는다.

### 3.3 중첩의 수리적 예시

공통 척도가 확보된 단일 영역에서 두 집단의 밀도 $f_1,f_2$에 대해 중첩계수를 정의한다.

$$O=\int_{-\infty}^{\infty}\min(f_1(z),f_2(z))\,dz,\qquad 0\le O\le1.$$

동일 분산 $\sigma^2>0$의 정규분포라면, 밀도가 교차하는 중점에서 적분을 나누어

$$O=2\Phi\left(-\frac{|\mu_1-\mu_2|}{2\sigma}\right).$$

독립적으로 추출한 두 개체의 비교 확률은

$$\Pr(Z_1>Z_2)=\Phi\left(\frac{\mu_1-\mu_2}{\sqrt2\sigma}\right).$$

$\Phi$는 표준정규 누적분포함수다. 중첩계수와 개체 간 우위 확률은 서로 다른 통계량이다.

| 평균 차이 / 공통 표준편차 | 중첩계수 | 첫 집단의 개체 우위 확률 |
|---:|---:|---:|
| 0 | 1.0000 | 0.5000 |
| 1 | 0.6171 | 0.7602 |
| 2 | 0.3173 | 0.9214 |
| 3 | 0.1336 | 0.9831 |
| 4 | 0.0455 | 0.9977 |

이 수치는 합성 모형의 결과(M)이며 인간, 까마귀, 개, 돌고래 등의 실측치가 아니다. 정규분포의 무한 지지집합 때문에 유한한 평균 차이에서는 항상 양의 중첩이 존재한다. 따라서 실제 종의 중첩을 이 가정만으로 입증할 수 없다. 유계 분포, 비정규 혼합분포 및 측정 오차를 고려한 후속 분석이 필요하다.

## 4. 에너지 제약과 진화적 인지 투자

### 4.1 생물학적 근거

뇌 조직은 대사 비용을 요구한다. Herculano-Houzel [6,7]은 신경세포 수와 뇌 에너지 사용의 관계 및 인간 뇌의 영장류적 스케일링을 검토했다. Isler와 van Schaik [8]은 큰 뇌의 비용을 총 에너지 공급 증가 또는 다른 기능에 대한 자원 배분 변화로 충당하는 일반적 틀을 제안했다. Navarrete 등 [9]은 100종 포유류(영장류 23종 포함) 자료에서 제지방량을 통제했을 때 뇌 크기와 소화기관 질량 사이에 기대된 음의 관계를 발견하지 못했다. 그러므로 뇌와 장의 단순한 일대일 교환을 보편 법칙으로 채택하지 않는다.

### 4.2 최적화 모형

인지 투자 $x\ge0$를 무차원화한 자원 배분 변수로 정의한다. $A\ge0$는 환경에서 인지 투자의 편익 강도, $c>0$는 선형 비용, $d\ge0$는 증가하는 한계비용, $B\ge0$는 투자 가능 상한이다. 목적함수는 기준 대비 로그 적응도에 대한 설명용 대리변수다.

$$F(x)=A\ln(1+x)-cx-\frac{d}{2}x^2,\qquad 0\le x\le B.$$

모든 계수는 무차원이며 와트나 kcal 단위의 실측치가 아니다. 물리적 자원량 $E$와 기준 에너지 $E_0>0$를 설정하면 $x=E/E_0$로 연결할 수 있으나, 본 연구에서는 그 변환을 보정하지 않았다.

$$F'(x)=\frac{A}{1+x}-c-dx,\qquad F''(x)=-\frac{A}{(1+x)^2}-d.$$

$A>c$이면 $F''<0$이고 유일한 무제약 양의 최적점이 존재한다. $A\le c$이면 $x^*=0$이며, $B=0$에서도 투자량은 0이다. $A>c$인 경우

$$x^*=\begin{cases}\min(B,A/c-1),&d=0,\\
\min\left(B,\frac{2(A-c)}{c+d+\sqrt{(c+d)^2+4d(A-c)}}\right),&d>0.
\end{cases}$$

내부해에서 암묵미분하면 $D=A/(1+x^*)^2+d>0$에 대해

$$\frac{\partial x^*}{\partial A}=\frac{1}{(1+x^*)D}>0,\quad
\frac{\partial x^*}{\partial c}=-\frac1D<0,\quad
\frac{\partial x^*}{\partial d}=-\frac{x^*}{D}<0.$$

경계에서는 약한 단조성만 주장할 수 있으며, $B$가 증가해도 무제약 최적점 이상에서는 투자가 늘지 않는다.

### 4.3 민감도 분석

| 편익 A | 비용 c | 곡률 d | 상한 B | 최적 투자 x* |
|---:|---:|---:|---:|---:|
| 4 | 1 | 0.5 | 10 | 1.372281 |
| 4 | 0.5 | 0.5 | 10 | 1.828427 |
| 8 | 1 | 0.5 | 10 | 2.531129 |
| 4 | 1 | 0.5 | 1 | 1.000000 |
| 4 | 1 | 0 | 10 | 3.000000 |

동봉된 Python 코드는 54개 투자 시나리오와 6개 분포 시나리오를 결정론적으로 계산한다. 예시는 특정 환경에서 추가 투자의 한계편익이 비용과 같아질 수 있음을 보인다. 자연선택이 전역 최적점을 계산하거나 의도적으로 지능을 설계한다는 뜻은 아니다. 유전적 변이, 역사적 제약, 유전적 부동, 성선택, 빈도의존적 선택, 변화하는 환경 및 적응 지형의 다봉성은 생략되었다. 환경의 편익 구조가 달라지면 최적점도 이동한다. 따라서 인간의 진화가 종료되었다거나 인간이 생물학적 지능의 마지막 단계라는 결론은 성립하지 않는다.

## 5. 집단 인지와 기존 인지자원 모형의 연결

누적문화는 개인의 학습 능력만으로 설명하기 어려운 장기적 성취를 가능하게 한다. Mesoudi와 Thornton [10]은 누적문화의 핵심 기준과 확장 기준을 구분한다. 인간의 과학과 제도를 개별 뇌의 연산 성능으로 환원하거나, 다른 동물의 사회학습을 인간과 동일한 누적문화로 간주하지 않는다.

집단 지식의 간단한 장부 모형을 제안한다.

$$K_{t+1}=(1-\delta)K_t+u_t,\quad 0<\delta\le1,\quad u_t\ge0.$$

$K_t$는 과제별로 정의한 지식 재고, $\delta$는 소실률, $u_t$는 해당 기간 검증되어 추가된 지식이다. $u_t=u$가 일정하면 정상상태는 $K^*=u/\delta$다. 이 식은 문화 진화의 완전한 모형이 아니라 개인 능력과 집단 축적을 분리하기 위한 장부다. 실제 지식은 중복·오류·상호보완성 및 네트워크 구조를 포함한다.

상위 저장소의 인지자원 총량 $C_{\rm total}=\sum_i N_i q_i s_i$는 집단 수, 품질, 가용성을 결합한다. 본 연구는 단일 $q_i$의 임의적 종간 배수화를 피하기 위해 과제별 처리량으로 확장한다.

$$C_d=\sum_i N_i a_i r_{id}p_{id},\qquad \eta_d=C_d/P_{\rm system}.$$

$N_i$는 시스템 수, $a_i\in[0,1]$는 가용률, $r_{id}$는 과제 시도 수/초, $p_{id}$는 공통 평가기준에서의 성공률이다. $C_d$의 단위는 성공 과제/초, 전체 전력 $P_{\rm system}>0$은 W, $\eta_d$는 성공 과제/J이다. 병렬 처리 독립성과 동일 과제 정의를 가정하며, 통신·검증·중복 비용이 있으면 실제 처리량은 달라진다. 인간의 경우 뇌 전력만 포함한 수치와 인체·생활 인프라 전체를 포함한 수치를 구분해야 하며, AI의 경우 가속기 외에도 메모리·네트워크·냉각·전력변환 및 학습 비용의 경계를 명시해야 한다.

## 6. 인공 지능, BCI와 자율성

### 6.1 인공 시스템의 조건부 비교

인공 계산은 하드웨어 교체, 복제, 병렬화 및 외부 전력 공급을 통해 일부 생물학적 제약을 다르게 다룰 수 있다. 그러나 전력·폐열·메모리·통신·제조·유지보수·알고리즘·데이터의 제약이 사라지지 않는다. 특정 과제에서 인간보다 높은 처리량이 일반지능, 자율적 목표 설정, 자기재생산 또는 주관적 경험을 입증하지도 않는다. 초지능의 도래 시점이나 인간 대비 지능 배수를 예측할 근거는 본 연구에 없다.

### 6.2 신경 인터페이스의 증거와 시나리오

Flesher 등 [11]은 사지마비 참가자 한 명에서 운동피질 신호 기록과 체성감각피질 미세자극을 결합하여 로봇 팔 과제의 중앙 수행 시간이 20.9초에서 10.2초로 감소했다고 보고했다. 이는 해당 참가자와 임상 과제에서 촉각 피드백의 효용을 보인 사례이지 인구집단 전체의 효과 추정치가 아니다. Willett 등 [12]의 발화 신경보철 연구는 신경 신호 해독의 별도 사례다. 신경 신호 기록, 제한된 감각 자극, 기억의 임의 기록, 의식의 업로드, 완전 몰입형 가상현실은 서로 다른 기술적 문제다. 특정 회사의 상용화 일정, 정신질환 치료 효과 및 수십 년 내 완전 가상세계 구현은 본 연구에서 확인하거나 예측하지 않는다.

### 6.3 도덕적 지위와 안전한 선택

인지 능력에서의 우위가 통치권 또는 타인의 자유를 박탈할 권리를 부여한다는 추론은 성립하지 않는다. 이를 부정하려면 지능 외에도 고통 가능성, 권리, 자율성, 관계 및 정의에 관한 윤리적 전제가 필요하다. 본 논문은 사람의 기본권을 인지능력이나 생산성에 따라 차등하지 않는다는 규범적 입장을 채택한다. 비인간 동물과 잠재적 인공 의식의 도덕적 고려는 별도의 불확실성 하에서 논의한다.

Ienca와 Andorno [13]의 신경권 논의를 참고하여 미래 신경 인터페이스에는 다음 최소 조건을 제안한다: 이해 가능한 사전 동의와 반복 확인, 불이익 없는 철회 및 안전한 종료 경로, 정신적 사생활과 목적 제한, 외부 감독과 감사, 장애·경제적 지위에 따른 차별 방지, 안전성과 장기 부작용에 대한 독립 검증. 쾌락이나 만족도가 높아도 선택권 박탈을 정당화하지 않는다. 신경기술의 임상적 사용은 해당 연구윤리·규제 절차에 따라야 한다. 이 논문은 신경 자극 방법이나 개인에 대한 치료 지침을 제공하지 않는다.

영혼, 자유의지 및 현상적 의식의 존재 여부는 본 모형으로 판정할 수 없다. 행동 지표나 자기보고만으로 의식에 대한 충분조건을 확정하지 않으며, 종교적·형이상학적 견해를 경험적 반증 없이 배제하지 않는다.

## 7. 검증 가능한 후속 연구 설계

| 가설 | 관측 및 분석 | 반증 또는 약화 조건 |
|---|---|---|
| H1: 공통 척도의 일부 과제에서 종간 중첩이 존재한다 | 감각·운동 접근성을 맞춘 복수 과제, 계층적 문항반응 모형, 중첩의 불확실성 구간 | 사전 정의한 영역에서 불변성 확보 후 중첩이 실질적으로 무시할 수준 |
| H2: 인지 투자에 체감 편익과 증가 비용이 작용한다 | 뇌 대사·생애사·환경 복잡성 자료, 계통 비교 및 대안 모형의 외부 검증 | 단조 증가·임계값·다봉 모형이 반복적으로 더 잘 예측하거나 계수 부호가 불일치 |
| H3: 집단 지식 축적이 개인 능력과 독립적인 설명력을 가진다 | 사회학습 조건을 통제한 과제, 집단 규모와 정보 전달 충실도 조작 | 개인 수행 모형 대비 집단 변수의 외부 예측 개선이 없음 |
| H4: 시스템 경계에 따라 인지 에너지 효율 비교가 달라진다 | 동일 과제·정확도·지연 제약에서 에너지 계측, 전체 인프라 포함 민감도 | 시스템 경계 변경에도 비교 결과가 실질적으로 불변 |

H1의 경우 실제 종간 비교 전에 측정 불변성, 반복 측정 신뢰도, 최소 실질 중첩 기준, 표본수 및 다중비교 계획을 사전등록한다. 관측치의 독립성을 가정하지 않고 개체·기관·종의 계층 구조와 계통 상관을 반영한다. 점추정과 신뢰구간 또는 사후분포를 함께 보고한다. 인간·동물 대상 신규 실험은 연구윤리 심의 및 적절한 복지 절차를 전제로 한다. H2의 관찰적 연관을 인과효과로 해석하지 않으며, 신경세포 수와 에너지 소비의 단순 비율을 지능 배수로 바꾸지 않는다.

## 8. 논의 및 한계

이 연구의 기여는 새로운 생물학적 법칙의 발견이 아니라, 서로 혼동되기 쉬운 인지적 연속성·비용 최적화·문화적 누적·도덕적 지위의 논점을 명시적 변수와 반증 가능 조건으로 연결하는 데 있다. 개체 간 중첩과 집단 평균 차이는 양립할 수 있지만 실제 중첩의 크기는 측정이 필요하다. 인간의 누적문화와 언어가 질적 차이를 낳을 수 있다는 경쟁 설명도 열어 둔다. 진화적 비용 모형의 로그 편익과 이차 비용은 편의적 함수형이며 실측 적합도, 파라미터 불확실성, 계통 보정이 없다. 환경 변화와 문화적 피드백을 모형에 통합하면 결과가 달라질 수 있다.

문헌 검토는 비체계적이며, 최신 연구 전체를 포괄하지 않는다. Python 검증은 산술과 모형 내부 일관성에 한정된다. 원자료의 재분석, 동료심사, 정식 저자 기여 확인, Lean 형식 검증 및 임상·정책 실증은 수행하지 않았다. 미래 AI 시나리오는 가능성 탐색이지 기술 예측이 아니다.

## 9. 결론

인간의 인지적 특수성은 다른 동물과의 공통 기원 및 일부 능력의 수렴 가능성과 양립한다. 인지 투자에 대한 에너지 제약은 유한한 적응적 최적점을 설명할 수 있지만, 진화의 종료를 의미하지 않는다. 외부 계산과 누적문화는 인지자원 분석의 단위를 개인에서 시스템으로 확장한다. 이러한 확장은 인간의 존엄이나 자유를 성능 순위로 환원할 근거가 되지 않는다. 후속 연구는 비교 가능한 과제, 측정 불변성, 실제 에너지 계측, 계통 비교 및 독립적인 윤리 검토에 집중해야 한다.

## 참고문헌

1. Emery, N. J., & Clayton, N. S. (2004). The mentality of crows: convergent evolution of intelligence in corvids and apes. *Science*, 306, 1903–1907. https://doi.org/10.1126/science.1098410
2. Olkowicz, S., et al. (2016). Birds have primate-like numbers of neurons in the forebrain. *PNAS*, 113, 7255–7260. https://doi.org/10.1073/pnas.1517131113
3. Reiss, D., & Marino, L. (2001). Mirror self-recognition in the bottlenose dolphin: a case of cognitive convergence. *PNAS*, 98, 5937–5942. https://doi.org/10.1073/pnas.101086398
4. Plotnik, J. M., de Waal, F. B. M., & Reiss, D. (2006). Self-recognition in an Asian elephant. *PNAS*, 103, 17053–17057. https://doi.org/10.1073/pnas.0608062103
5. Swift, K. N., & Marzluff, J. M. (2015). Wild American crows gather around their dead to learn about danger. *Animal Behaviour*, 109, 187–197. https://doi.org/10.1016/j.anbehav.2015.08.021
6. Herculano-Houzel, S. (2011). Scaling of brain metabolism with a fixed energy budget per neuron: implications for neuronal activity, plasticity and evolution. *PLoS ONE*, 6, e17514. https://doi.org/10.1371/journal.pone.0017514
7. Herculano-Houzel, S. (2012). The remarkable, yet not extraordinary, human brain as a scaled-up primate brain and its associated cost. *PNAS*, 109, 10661–10668. https://doi.org/10.1073/pnas.1201895109
8. Isler, K., & van Schaik, C. P. (2009). The expensive brain: a framework for explaining evolutionary changes in brain size. *Journal of Human Evolution*, 57, 392–400. https://doi.org/10.1016/j.jhevol.2009.04.009
9. Navarrete, A., van Schaik, C. P., & Isler, K. (2011). Energetics and the evolution of human brain size. *Nature*, 480, 91–93. https://doi.org/10.1038/nature10629
10. Mesoudi, A., & Thornton, A. (2018). What is cumulative cultural evolution? *Proceedings of the Royal Society B*, 285, 20180712. https://doi.org/10.1098/rspb.2018.0712
11. Flesher, S. N., et al. (2021). A brain-computer interface that evokes tactile sensations improves robotic arm control. *Science*, 372, 831–836. https://doi.org/10.1126/science.abd0380
12. Willett, F. R., et al. (2023). A high-performance speech neuroprosthesis. *Nature*, 620, 1031–1036. https://doi.org/10.1038/s41586-023-06377-x
13. Ienca, M., & Andorno, R. (2017). Towards new human rights in the age of neuroscience and neurotechnology. *Life Sciences, Society and Policy*, 13, 5. https://doi.org/10.1186/s40504-017-0050-1

## 공개 및 재현성 선언

- 연구 원고 및 코드는 저장소의 기존 Apache-2.0 라이선스 적용을 따른다. 인용 논문의 권리는 각 권리자에게 있다.
- AI 지원을 사용해 문헌 탐색, 원고 작성, 수식 정리, 코드 및 테스트를 구성했다. 저자 자격과 최종 학술적 책임은 인간 연구자가 검토하고 확정해야 한다.
- 원 대화 및 참여자 식별정보는 배포하지 않는다. 새로운 인간·동물 대상 연구는 수행하지 않았다.
- 코드 실행: 해당 폴더에서 python -m unittest -v 및 python model.py > results.csv.
- 독립 DOI 및 정식 학술지 게재는 아직 이루어지지 않았다.
