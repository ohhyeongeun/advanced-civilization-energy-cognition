# 배분 모형의 Lean 검증 범위

## 수학적 대상

`CognitiveEvolution/Allocation.lean`은 유한한 과제 집합에 대해 다음 **실수 모형**을 다룬다.

\[
J(q)=\sum_i\{u_i\log(1+q_i)-c_iq_i\},\qquad
q_i\geq0,\quad\sum_iq_i\leq B.
\]

Python 코드와의 대응은 $u_i=w_i b_i$, $c_i=\lambda k_i$다. 원래 구현은 $u_i>0$, $c_i\geq0$, $0\leq B\leq1$을 요구한다. Lean의 최적성 정리는 더 넓은 범위의 선형 비용과 예산에서도 성립하지만, 이것이 입력의 과학적 의미를 넓혀 주지는 않는다. 로그의 인수는 비음수 배분 때문에 항상 양수다.

## 핵심 정리

| 선언 | 형식적으로 확인하는 내용 |
|---|---|
| `log_one_add_tangent` | 비음수 $x,y$에서 $\log(1+x)\leq\log(1+y)+(x-y)/(1+y)$. |
| `log_one_add_tangent_strict` | 같은 조건에서 $x\ne y$이면 위 부등식이 엄격하다. |
| `payoff_tangent`, `payoff_tangent_strict` | 양의 효용 가중치와 선형 비용을 포함한 각 과제의 접선 상계. |
| `kkt_linear_nonpos` | KKT 조건을 만족하는 배분에서 다른 허용 배분으로 이동할 때 선형화된 목적함수의 증가량은 0 이하. |
| `objective_le_of_kkt` | 비음수 효용 가중치 아래 KKT 조건은 전역 최적성의 충분조건. |
| `objective_gap_le_of_approximate_kkt` | 한계편익·과제별 상보성의 오차가 남을 때 목적함숫값 차이의 실수 상계. |
| `objective_lt_of_ne_of_kkt` | 모든 효용 가중치가 양수이면 서로 다른 모든 허용 배분의 목적함숫값이 엄격히 작다. |
| `allocation_eq_of_objective_eq_of_kkt` | 같은 최적 목적함숫값을 갖는 허용 배분은 동일하다. |
| `closedAllocation_eq_zero_iff`, `closedAllocation_pos_iff` | 양의 분모에서 $q_i=\max(0,u_i/(c_i+\nu)-1)$의 비활성·활성 조건. |
| `closedAllocation_stationarity` | 위 배분식은 과제별 한계편익 및 상보성 조건을 만족한다. |
| `closedAllocation_kkt` | 예산 제약과 예산 상보성을 추가하면 위 배분식이 전체 KKT 조건을 만족한다. |
| `closedAllocation_optimal`, `closedAllocation_unique` | 위 명시된 가정 아래 배분식은 전역 최적해이며 유일하다. |
| `closedAllocation_zero_multiplier_optimal` | $\nu=0$인 내부해가 예산보다 작을 때, 시간을 남기는 배분의 최적성. |
| `zero_allocation_optimal` | 모든 과제의 초기 한계편익이 0 이하이면 시간을 전혀 배정하지 않는 해의 최적성. |
| `equal_two_task_kkt`, `equal_two_task_optimal` | $u=(1,1),c=(0,0),B=1$에서 $q=(1/2,1/2),\nu=2/3$인 정확한 합성 사례. |

모든 선언은 `CognitiveEvolution.Allocation` 이름공간에 있다. 가중치가 양수일 때의 유일성은 단순히 오목성을 가정한 것이 아니라 엄격한 로그 접선 부등식과 유한 합으로 증명한다.

## KKT 가정은 무엇인가

`KKT` 구조는 다음을 명시적으로 요구한다.

1. $q_i\geq0$ 및 $\sum_iq_i\leq B$.
2. 예산 승수 $\nu\geq0$.
3. 각 과제의 한계편익 $m_i=u_i/(1+q_i)-c_i$가 $\nu$ 이하.
4. 과제별 상보성 $(\nu-m_i)q_i=0$.
5. 예산 상보성 $\nu(B-\sum_iq_i)=0$.

따라서 **형식화의 핵심 결론은 “이 가정이 성립하면 최적해다”**이다. 합성 균형 사례는 가정을 실제로 만족하는 정확한 유리수 입력을 제공한다. 임의의 실수 입력에 대해 승수를 찾는 알고리즘의 종료나 오차 한계를 이 문서의 정리로 대체하지 않는다.

닫힌 배분식의 정리에는 모든 $c_i+\nu>0$라는 가정이 있다. Lean에서 나눗셈은 0에서도 정의되는 총함수이므로, 이 조건을 생략하면 수학적 문제와 다른 식을 다룰 위험이 있다. Python은 분모가 0이고 효용이 양수인 경우 무한 수요로 처리하여 예산이 활성화된 분기로 이동한다. 그 분기 선택과 부동소수점 연산까지 Lean으로 검증한 것은 아니다. 일반 KKT 충분조건 자체는 닫힌 배분식을 사용하지 않는다.

## 근사 계산의 오차를 연결하는 정리

허용 배분 $q$와 $\nu\geq0$, $\varepsilon\geq0$에 대해 정확한 실수로 다음이 성립한다고 가정한다.

\[
m_i\leq\nu+\varepsilon,\qquad
(\nu-m_i)q_i\leq\delta_i,\qquad
m_i=\frac{u_i}{1+q_i}-c_i.
\]

그러면 모든 허용 배분 $x$에 대해 다음 상계가 성립한다.

\[
J(x)-J(q)\leq
\nu\left(B-\sum_iq_i\right)+\varepsilon B+\sum_i\delta_i.
\]

이 정리는 예산을 사용하지 않은 정도, 한계편익 조건의 위반 정도, 과제별 상보성의 오차를 각각 드러낸다. 예산 승수가 양수인데 배정된 시간이 예산에 크게 못 미치는 계산 결과는 첫 번째 항에서 큰 오차를 남길 수 있다. 단순히 배분이 음수가 아니고 예산 이내라는 사실만으로 최적성을 인정하지 않는다.

진단에서는 $\varepsilon$을 모든 양의 한계편익 초과량의 상계로, $\delta_i$를 각 양의 상보성 잔차의 상계로 선택할 수 있다. 단, 보통의 부동소수점 계산으로 얻은 진단값은 정확한 실수의 상계임이 보장되지 않는다. 이 정리를 수치 인증서로 적용하려면 입력·허용성·잔차를 포함하여 구간 산술 또는 다른 검증된 수치 방법으로 가정을 확인해야 한다.

## 실제 구현과의 경계

- Lean 정리는 정확한 실수 산술과 정확한 등식·부등식을 사용한다. Python 구현은 IEEE 부동소수점 연산, 유한 반복의 이분법, 근사적인 수치 정밀도를 사용한다.
- Python에서 계산한 승수에 부동소수점 잔차가 있다는 사실과 Lean에서 정확한 실수 부등식을 가정한다는 사실을 구별한다. 잔차에서 목적함숫값 차이로 가는 실수 오차상계 정리는 포함했지만, 실제 부동소수점 잔차가 그 가정을 만족한다는 구간 산술 인증은 포함하지 않았다.
- Python 테스트는 경계·자원 보존·독립적인 격자 비교 등 구현의 유용한 점검이다. 그것만으로 모든 부동소수점 입력의 정확성이 증명되지는 않는다.
- 이 파일은 주어진 양의 효용 계수의 식별 가능성, 실제 사람이 이 목적함수를 최적화하는지 여부, 스트레스의 효과 방향, AI의 정서·의식 또는 도덕적 지위를 증명하지 않는다.
- 기존 데이터 분석의 표본 추출·측정·통계 가정은 별도의 경험적 검증 대상이다. 합성 예시의 형식적 최적성은 해당 데이터가 이 모형을 입증한다는 뜻이 아니다.

## 의존성과 실행

루트의 Lake 프로젝트는 Lean `v4.19.0`과 mathlib `v4.19.0`의 커밋 `c44e0c8ee63ca166450922a373c7409c5d26b00b`에 맞춰 고정한다. 수학 라이브러리에서 직접 사용하는 핵심 로그 정리는 `Real.log_le_sub_one_of_pos`, `Real.log_lt_sub_one_of_pos`, `Real.log_div`다.

- 고정한 mathlib 로그 소스: <https://github.com/leanprover-community/mathlib4/blob/c44e0c8ee63ca166450922a373c7409c5d26b00b/Mathlib/Analysis/SpecialFunctions/Log/Basic.lean>
- 고정한 유한 합의 순서 정리: <https://github.com/leanprover-community/mathlib4/blob/c44e0c8ee63ca166450922a373c7409c5d26b00b/Mathlib/Algebra/Order/BigOperators/Group/Finset.lean>

`formal` 디렉터리에서 개별 파일의 확인 명령은 다음과 같다.

```bash
lake env lean -DwarningAsError=true CognitiveEvolution/Allocation.lean
```

**개별 파일 검증 기록:** 2026-12-28, 위 명령을 Lean `v4.19.0`과 고정한 mathlib에서 실제 실행하여 종료 코드 0, 경고·오류 출력 없음으로 완료했다. 배분 모듈의 20개 정리가 해당 검사에 포함된다.

프로젝트 전체의 실제 빌드 및 신뢰 가정 점검 기록은 루트 검증 보고서를 따른다. 소스의 존재, 개별 파일의 성공적인 컴파일, 전체 프로젝트의 빌드 성공은 각각 구별해서 보고해야 한다.
