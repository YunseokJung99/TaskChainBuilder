# 🔗 TaskChainBuilder

> 큰 프로젝트를 **독립적인 Task Node들의 Chain**으로 변환하는 AI Agent

TaskChainBuilder는 복잡한 프로젝트를 단순한 할 일 목록(To-do list)으로 나열하지 않습니다.
대신 입력(Input)과 출력(Output)이 명확히 정의된 **Task Node들의 Chain**으로 변환합니다.
이전 Node의 Output이 다음 Node의 Input이 되며, 사용자는 전체 프로젝트가 아니라 **현재 Node 하나에만 집중**하면 됩니다.

---

## 핵심 개념

각 Task Node는 함수처럼 동작합니다.

```
Node(InputSchema) -> OutputSchema
```

각 Node는 다음 요소를 가집니다.

- `Goal` — 이 Node가 달성할 작은 목표
- `Required Input` — 실행에 필요한 입력
- `Output` / `Output Schema` — 산출물과 그 형식
- `Task Summary` — 수행할 작업 요약
- `Done Condition` — 완료 판단 기준
- `Next Node` — 다음 Node와의 연결

Input/Output Schema는 Node들을 연결하는 **인터페이스**입니다. 이 인터페이스 덕분에 각 Node를 독립적으로 실행·검증·교체할 수 있습니다.

### Node 교체 (Node Swapping)

상황이 바뀌면 특정 Node를 **동일한 Output Interface를 유지하는** 다른 Node로 교체할 수 있습니다.
예) `InternetSetupNode` → `CleaningPlanNode` (둘 다 Output은 `SetupTaskBlock`)
→ 두 Node의 Output이 같으므로 뒤쪽 Node(`MoveInDayPlan`)는 수정 없이 그대로 작동합니다.

---

## 대표 시연 시나리오 — "첫 자취방 입주 프로젝트"

혼자 사는 사회초년생이 첫 자취방에 입주할 때, 계약 확인 → 하자 점검 → 집주인 연락 → 인터넷/공과금 세팅 → 입주 당일 실행까지 여러 단계가 연결되어 있습니다. TaskChainBuilder는 이를 7개 Node Chain으로 변환합니다.

```
Project Input
   ↓
[N1] MoveInContext 생성        → MoveInContext
[N2] RiskRegister 생성         → RiskRegister
[N3] InspectionChecklist 생성  → InspectionChecklist
[N4] DefectReport 생성         → DefectReport
[N5] LandlordMessage 생성      → LandlordMessage
[N6] SetupTaskBlock 생성 🔄    → SetupTaskBlock   (교체 가능)
[N7] MoveInDayPlan 생성        → MoveInDayPlan
   ↓
Final Output Package
```

---

## 실행 방법

```bash
pip install -r requirements.txt
cp .env.example .env      # (선택) OpenAI 키 입력
streamlit run app.py
```

**API Key가 없어도 Demo mode로 전체 시연이 가능합니다.**
"첫 자취방 입주 예시 불러오기" → "Task Chain 생성하기" → "Node 교체 예시 실행" 순서로 동작합니다.

Gemini 무료 API 키 발급: https://aistudio.google.com/apikey

`.env` 예시:

```
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.0-flash
```

---

## 배포 (외부 URL)

가장 간단한 방법은 **Streamlit Community Cloud** 입니다.

1. 이 폴더를 GitHub public repository에 push
2. https://share.streamlit.io 에서 repo 연결, main file: `app.py`
3. (선택) Settings → Secrets 에 `GEMINI_API_KEY` 등록 — 없어도 Demo mode 동작
4. 배포된 URL을 과제로 제출 (외부에서 접속 가능)

대안: Hugging Face Spaces, Render, Railway.

---

## 프로젝트 구조

```
taskchain-builder/
  app.py                # Streamlit 진입점 (메인/동작 화면)
  requirements.txt
  README.md
  .env.example
  .streamlit/config.toml
  src/
    chain_schema.py     # Pydantic 데이터 모델 + 검증
    demo_data.py        # 7-Node demo chain + 교체 Node
    llm.py              # OpenAI 연동 + fallback
    render.py           # Chain 시각화 / Node 상세 UI
    swap.py             # Node 교체 + 영향 분석
```

---

## 과제 제출 참고 — AS-IS / TO-BE

### AS-IS
혼자 사는 사회초년생은 첫 자취방 입주처럼 여러 단계가 연결된 큰 프로젝트를 혼자 처리해야 한다. 기존 체크리스트나 일정관리 도구는 해야 할 일을 나열해주지만, 각 작업의 입력·출력·완료 기준이 명확하지 않아 사용자가 여전히 전체 흐름을 머릿속으로 관리해야 한다. 또한 개인 상황이 바뀌면 기존 계획 전체를 다시 수정해야 해 부담이 크다.

### TO-BE
TaskChainBuilder는 사용자가 입력한 목표, 컨셉 요약, Primary Input, Final Output을 바탕으로 프로젝트를 독립적인 Task Node들의 Chain으로 변환한다. 각 Node는 Goal, Required Input, Output Schema, Task Summary, Done Condition을 포함하며, 이전 Node의 Output이 다음 Node의 Input으로 연결된다. 사용자는 현재 Node 하나에만 집중하면 되고, 상황 변화가 생기면 특정 Node만 추가·삭제·교체해 전체 Chain을 유연하게 재구성할 수 있다.

### 예상 효과
- 프로젝트 초기 구조화 시간: 60분 → 10분
- 첫 실행 단계 도출 시간: 30분 → 3분
- 계획 수정 범위: 전체 재작성 → 특정 Node 교체
- 사용자가 동시에 고려해야 하는 작업 수: 전체 프로젝트 N개 → 현재 Node 1개
- 누락된 준비 항목 확인 시간: 40분 → 10분

---

*본 도구는 법적 판단이 아니라 생활 준비를 보조하기 위한 "확인 항목 / 문의 문구 / 체크리스트" 중심의 Agent입니다.*
