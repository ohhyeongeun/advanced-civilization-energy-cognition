# Lean 4 verification · v0.3.0

이 프로젝트는 논문의 **정확한 실수 모형**을 형식화한다. 저장소 전체를 받은 상태에서
사용한다. 상위 `CivilizationModel.lean`도 같은 Lake 빌드에 포함되므로 이 폴더만
따로 복사하면 상위 파일을 찾을 수 없다.

## 고정된 환경과 검증 범위

- Lean: `leanprover/lean4:v4.19.0`.
- Mathlib: `c44e0c8ee63ca166450922a373c7409c5d26b00b` (`v4.19.0`).
- 모든 전이 의존성의 커밋: `lake-manifest.json`.
- 실행 결과 및 각 소스 SHA-256: [formal-validation.json](../reports/formal-validation.json).

| 모듈 | 이름 있는 정리·보조정리 수 | 검증 범위 |
|---|---:|---|
| CognitiveEvolution/Investment.lean | 27 | 로그 편익·선형 및 이차 비용 모형의 닫힌 해, 예산 제약, 전역 최적성·유일성 |
| CognitiveEvolution/Allocation.lean | 20 | 로그 배분 모형의 KKT 충분조건·유일성·활성 집합·근사 잔차 상계 |
| CognitiveEvolution/Throughput.lean | 28 | 처리량 비음수성·상한·단조성·재척도·식별 한계·회계 항등식 |
| 상위 CivilizationModel.lean | 22 | 기존 에너지·인지자원 시나리오의 대수 관계 |
| **합계** | **97** | 새 연구 정리 75개와 기존 정리 22개 |

`verify_formal.py`는 `lake build` 다음에 네 증명 소스를 각각
`-DwarningAsError=true`로 다시 검사한다. `Audit.lean`은 두 연구 namespace의
모든 선언에 대해 `Lean.collectAxioms`로 전이 공리 의존성을 조사한다.
허용 목록은 Lean의 표준 기반인 `propext`, `Classical.choice`, `Quot.sound`뿐이다.
미완성 증명이나 연구 명제를 새 공리로 선언한 증명은 통과시키지 않는다.
별도의 외부 독립 커널을 실행한 검증은 아니다.

## 재현 명령

공식 [Lean 설치 안내](https://lean-lang.org/install/manual/)에 따라 Elan을 설치한 뒤:

```bash
cd studies/cognitive-evolution/formal
lake exe cache get Mathlib.Analysis.SpecialFunctions.Log.Basic Mathlib.Tactic Mathlib.Algebra.BigOperators.Fin
lake build
cd ..
python3 verify_formal.py
```

최종 명령은 `reports/formal-validation.json`에 성공·실패, 실제 Lean 버전, 고정 의존성,
소스 해시, 정리 수, 개별 공리 의존성 및 실행 단계를 기록한다. 최초 설치에는
Lean 바이너리와 Mathlib 의존성·컴파일 캐시 다운로드가 필요하다. 설치 시간과
증명 자체의 검사 시간을 혼동하지 않는다.

## 핵심 명제의 의미

### 투자 모형

`Investment.optimum_correct`와 `optimum_unique`는
`A >= 0`, `c > 0`, `d >= 0`, `B >= 0`에서

\[
F(x)=A\log(1+x)-cx-dx^2/2,\qquad 0\le x\le B
\]

의 분기별 해가 유일한 전역 최적해임을 보인다. `A <= c`, `d = 0`, `d > 0`,
`B = 0`을 포함한다. Python의 유리화된 제곱근 식과 통상적인 양의 근의 동치도
증명한다. 로그 접선 부등식을 이용하며, 비교정태의 모든 편미분식이나 정규분포
중첩 계산까지 형식화한 것은 아니다.

### 배분 모형

`u_i = w_i b_i`, `c_i = lambda k_i`로 두면

\[
J(q)=\sum_i[u_i\log(1+q_i)-c_iq_i],\quad q_i\ge0,\quad\sum_iq_i\le B.
\]

`objective_le_of_kkt`는 비음수 효용 계수·승수, 허용 배분, 한계값 조건 및
예산 상보성 아래 전역 최적성을 증명한다. 양의 효용 계수에서는 유일성도 보인다.
`closedAllocation_optimal`의
`q_i = max(0, u_i/(c_i+nu)-1)`는 **양의 분모**, 예산 제약 및 상보성 조건을
요구한다. 승수의 존재나 Python 이분법이 그 승수를 정확히 계산한다는 명제를
가정 없이 얻은 것은 아니다.

근사 잔차 정리는 `m_i=u_i/(1+q_i)-c_i`, `m_i <= nu+epsilon`,
`(nu-m_i)q_i <= delta_i`와 두 배분의 허용성에서 다음을 보인다.

\[
J(x)-J(q)\le\nu(B-\sum_iq_i)+\varepsilon B+\sum_i\delta_i.
\]

Python 보고서에서 같은 식을 계산하지만 일반 부동소수점 진단이다. 오차를 바깥쪽으로
반올림한 구간 산술 인증은 제공하지 않는다.

### 처리량과 식별

`Throughput.same_block_accounting_identity`는 양의 분모 아래

\[
\frac{T_a}{T}\frac{T_d}{T_a}\frac{n}{T_d}\frac{s}{n}=\frac{s}{T}
\]

를 증명한다. 같은 블록으로 모든 인자를 산출해 관측값과 맞추는 일은 회계 확인이며
독립 예측이 아니다. `nonidentifiable_allocation_rate`는 처리량만 관찰하고 속도에
별도 상한을 두지 않으면 서로 다른 `(q,r)`가 같은 결과를 만든다는 구체적 증인이다.

## 수학적 검증과 실제 가능성의 경계

실수 타입은 단위를 자동 검사하지 않는다. 시스템 수 `N`도 실수로 완화한 정리이며,
Python의 정수 입력 제한은 별도의 구현 조건이다. 처리량의 단조성은 나머지 인자를
고정한 조건부 명제다. `q`의 증가로 성공률이나 시도 속도가 변하지 않는다고 실증한
것은 아니다.

원고가 가정한 목적함수의 생물학적 적합성, 스트레스의 인과효과, 시대별 인간성 평가,
AI의 주관적 경험, 가상 에너지 기술의 실현 가능성은 이 증명으로 결론 나지 않는다.
실행·측정 단계는 [실행가능성 검토](../reports/feasibility-review.md),
[수치·속도 검사](../reports/practical-validation.json),
[별도 보정값을 이용한 CPU 시연](../reports/task-replay.json)에 기록했다.

공식 문서: [Lean 증명 검증](https://lean-lang.org/doc/reference/latest/ValidatingProofs/),
[Mathlib 의존성 사용](https://github.com/leanprover-community/mathlib4/wiki/Using-mathlib4-as-a-dependency).
