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

## 대표 시나리오 — "첫 자취방 입주 프로젝트"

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


---

*본 도구는 법적 판단이 아니라 생활 준비를 보조하기 위한 "확인 항목 / 문의 문구 / 체크리스트" 중심의 Agent입니다.*
