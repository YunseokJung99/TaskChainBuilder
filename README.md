# 🔗 TaskChainBuilder

> 큰 프로젝트를 **독립적인 Task Node들의 Chain**으로 변환하는 AI Agent

TaskChainBuilder는 복잡한 프로젝트를 단순한 할 일 목록(To-do list)으로 나열하지 않습니다.
대신 입력(Input)과 출력(Output)이 명확히 정의된 **Task Node들의 Chain**으로 변환합니다.
이전 Node의 Output이 다음 Node의 Input이 되며, 사용자는 전체 프로젝트가 아니라 **현재 Node 하나에만 집중**하면 됩니다.

각 Node의 Input/Output이 명확히 규격화되어 있기 때문에, 작은 Task 하나를 떼어내 **다른 AI나 도구에게 그대로 맡기기**에도 용이합니다.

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

Node 개수는 고정이 아닙니다. 프로젝트의 크기와 복잡도에 따라 작게는 3~4개, 크게는 10개 이상으로 동적으로 나뉩니다.

### Node 교체 (Node Swapping)

상황이 바뀌면 특정 Node를 **동일한 Output Interface를 유지하는** 다른 Node로 교체할 수 있습니다.
예) `프로그램 초안 설계 (실내·협업 활동 중심)` → `프로그램 초안 설계 (근교 야외 액티비티 중심)` (둘 다 Output은 `프로그램 초안`)
→ 두 Node의 Output이 같으므로 뒤쪽 Node(`장소 및 예산 계획 수립`)는 수정 없이 그대로 작동합니다.

---

## 대표 시나리오 — "사내 팀 워크숍 기획"

신입사원이 팀 워크숍을 처음 기획할 때, 기본 정보 정리 → 컨셉 → 프로그램 → 장소·예산 → 진행표·준비물 → 안내문까지 여러 단계가 **순차적으로** 연결됩니다. 각 단계의 결과물이 다음 단계의 입력이 되므로, TaskChainBuilder는 이를 입력/출력이 명확한 Task Node Chain으로 변환합니다.

```
Project Input
   ↓
[node_1] 워크숍 기본 정보 분석              → 워크숍 핵심 요약
[node_2] 워크숍 컨셉 도출                  → 워크숍 컨셉
[node_3] 프로그램 초안 설계 🔄             → 프로그램 초안            (교체 가능)
[node_4] 장소 및 예산 계획 수립             → 장소 및 예산 계획
[node_5] 프로그램 상세화 및 준비 계획 확정    → 최종 프로그램 및 준비 계획
[node_6] 참석자 안내문 및 운영 체크리스트 작성 → 최종 워크숍 공지 및 운영 자료
   ↓
Final Output Package
```

---

## 실행 방법

```bash
pip install -r requirements.txt
cp .env.example .env      # (선택) Gemini 키 입력
streamlit run app.py
```

**API Key가 없어도 Demo mode로 전체 동작합니다.**
"사내 워크숍 기획 예시 불러오기" → "Task Chain 생성하기" → "Node 교체 예시 실행" 순서로 사용합니다.

Gemini 무료 API 키 발급: https://aistudio.google.com/apikey

`.env` 예시:

```
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.5-flash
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
    demo_data.py        # 기본 demo chain(사내 워크숍) + 예시 입력
    llm.py              # Gemini 연동 + fallback
    render.py           # Chain 시각화 / Node 상세 UI
    swap.py             # Node 교체 + 영향 분석
```
