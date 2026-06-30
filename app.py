"""TaskChainBuilder — 큰 프로젝트를 독립적인 Task Node Chain으로 변환하는 AI Agent.

Streamlit 웹앱 진입점.
- 메인 화면: 4개 입력 + 예시 불러오기 + Task Chain 생성
- 동작 화면: 생성된 Chain 시각화 + Node 상세 + Node 교체 예시
- Demo mode: API Key가 없어도 기본 demo chain으로 동작 가능
"""

from __future__ import annotations

import os

import streamlit as st

# .env 로드 (있으면)
try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    pass

# Streamlit Cloud의 Secrets(st.secrets)를 환경변수로 연결한다.
# (llm.py는 os.getenv로 키를 읽으므로, 배포 환경에서도 키가 인식되게 한다.)
try:
    for _k in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GEMINI_MODEL"):
        if _k in st.secrets and not os.getenv(_k):
            os.environ[_k] = str(st.secrets[_k])
except Exception:
    pass

from src.chain_schema import SwapCandidate, TaskChain, TaskNode
from src.demo_data import EXAMPLE_INPUT
from src.llm import generate_chain, has_api_key
from src.render import (
    inject_css,
    render_chain_overview,
    render_hero,
    render_node_detail,
    render_philosophy,
)
from src.swap import build_impact_text, swap_node

APP_NAME = "TaskChainBuilder"

st.set_page_config(page_title=APP_NAME, page_icon="🔗", layout="wide")
inject_css()


# ---------------------------------------------------------------------------
# Session state 초기화
# ---------------------------------------------------------------------------
def _init_state() -> None:
    defaults = {
        "project_goal": "",
        "concept_summary": "",
        "primary_input": "",
        "final_output": "",
        "chain": None,          # TaskChain | None
        "source": None,         # 생성 출처 라벨
        "selected_node": None,  # node_id
        "swapped": False,       # 교체 적용 여부
        "swap_before": None,    # 교체 전 (name, output) 스냅샷
        "swap_after": None,     # 교체 후 (name, output) 스냅샷
        "swap_situation": None,  # 교체를 부른 상황 설명
        "swap_impact": None,    # 교체 영향 설명 텍스트
        "pending_select": None,  # 다음 run에서 적용할 selectbox 선택값
    }
    for k, v in defaults.items():
        st.session_state.setdefault(k, v)


_init_state()


def load_example() -> None:
    st.session_state.project_goal = EXAMPLE_INPUT["project_goal"]
    st.session_state.concept_summary = EXAMPLE_INPUT["concept_summary"]
    st.session_state.primary_input = EXAMPLE_INPUT["primary_input"]
    st.session_state.final_output = EXAMPLE_INPUT["final_output"]


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("🔗 TaskChainBuilder")
    st.markdown(
        "큰 프로젝트를 **독립적인 Task Node들의 Chain**으로 변환합니다.\n\n"
        "각 Node는 `Goal`, `Required Input`, `Output Schema`, `Done Condition`을 "
        "가지며, 이전 Node의 Output이 다음 Node의 Input으로 연결됩니다."
    )
    st.divider()
    st.markdown("**사용법**")
    st.markdown(
        "1. 프로젝트 목표 입력\n"
        "2. 배경/맥락 입력\n"
        "3. 입력 자료·조건 입력\n"
        "4. 원하는 최종 결과물 입력\n"
        "5. Agent가 Task Node Chain으로 변환"
    )
    st.divider()
    if has_api_key():
        st.success("Gemini API 연결됨 — 실시간 생성 모드")
    else:
        st.info("Demo mode — API Key 없이도 사용 가능합니다.")
    force_demo = st.checkbox(
        "🧪 Demo 모드로 보기 (고정 예시)",
        value=not has_api_key(),
        help="체크하면 API 키가 있어도 미리 정의된 예시(사내 워크숍)로 동작합니다.",
    )


# ---------------------------------------------------------------------------
# 메인 화면 — 입력
# ---------------------------------------------------------------------------
render_hero(APP_NAME)

st.markdown("### 1️⃣ 프로젝트 입력")
cbtn1, cbtn2 = st.columns([1, 1])
with cbtn1:
    st.button("📋 사내 워크숍 기획 예시 불러오기", on_click=load_example, use_container_width=True)
with cbtn2:
    generate = st.button("🔗 Task Chain 생성하기", type="primary", use_container_width=True)

c1, c2 = st.columns(2)
with c1:
    st.text_area("Project Goal — 큰 프로젝트의 목표", key="project_goal", height=110,
                 placeholder="예) 첫 자취방 입주를 실수 없이 완료하고 리스크를 줄인다.")
    st.text_area("Primary Input — 현재 가진 자료와 조건", key="primary_input", height=140,
                 placeholder="예) 입주일, 계약 조건, 보증금/월세, 옵션, 인터넷 설치 여부 등")
with c2:
    st.text_area("Concept Summary — 프로젝트의 배경과 맥락", key="concept_summary", height=110,
                 placeholder="예) 사회초년생이 처음 독립하며 여러 단계를 혼자 처리해야 하는 상황")
    st.text_area("Final Output — 최종적으로 원하는 결과물", key="final_output", height=140,
                 placeholder="예) 체크리스트, 하자 점검표, 집주인 연락 문구, 입주 당일 실행표 등")


# ---------------------------------------------------------------------------
# Chain 생성
# ---------------------------------------------------------------------------
if generate:
    if not any(
        [
            st.session_state.project_goal.strip(),
            st.session_state.concept_summary.strip(),
            st.session_state.primary_input.strip(),
            st.session_state.final_output.strip(),
        ]
    ):
        st.warning("입력값이 비어 있습니다. '사내 워크숍 기획 예시 불러오기'를 눌러 시작해 보세요.")
    else:
        with st.spinner("프로젝트를 Task Node Chain으로 변환 중..."):
            chain, source = generate_chain(
                st.session_state.project_goal,
                st.session_state.concept_summary,
                st.session_state.primary_input,
                st.session_state.final_output,
                force_demo=force_demo,
            )
        st.session_state.chain = chain
        st.session_state.source = source
        st.session_state.selected_node = chain.nodes[0].node_id if chain.nodes else None
        st.session_state.swapped = False
        st.session_state.swap_before = None
        st.session_state.swap_after = None
        st.session_state.swap_situation = None
        st.session_state.swap_impact = None
        st.session_state.pending_select = None


# ---------------------------------------------------------------------------
# 동작 화면 — 결과
# ---------------------------------------------------------------------------
chain: TaskChain | None = st.session_state.chain

if chain is not None:
    st.divider()

    src = st.session_state.source
    if src == "llm":
        st.success("✅ Gemini API로 Task Chain을 생성했습니다.")
    elif src == "demo(forced)":
        st.info("🧪 Demo 모드 — 고정 예시(사내 워크숍)로 생성했습니다.")
    elif src == "demo(no_key)":
        st.info("✅ Demo mode로 Task Chain을 생성했습니다. (API Key 없이 사용 가능)")
    elif src == "demo(fallback)":
        st.warning("⚠️ API 응답 처리에 실패하여 fallback demo chain을 표시합니다. (정상 진행 가능)")

    st.markdown("### 2️⃣ 생성된 Task Node Chain")

    col_chain, col_detail = st.columns([1, 1.25], gap="large")

    with col_chain:
        render_chain_overview(chain)

    with col_detail:
        st.markdown("#### 🔍 Node 상세 보기")
        node_ids = [n.node_id for n in chain.nodes]
        labels = {n.node_id: f"[{n.node_id}] {n.node_name}" for n in chain.nodes}
        # widget 생성 전에만 selectbox 값을 안전하게 변경할 수 있다.
        if st.session_state.pending_select in node_ids:
            st.session_state.selected_node = st.session_state.pending_select
            st.session_state.pending_select = None
        if st.session_state.selected_node not in node_ids and node_ids:
            st.session_state.selected_node = node_ids[0]
        selected = st.selectbox(
            "확인할 Node를 선택하세요",
            options=node_ids,
            format_func=lambda x: labels.get(x, x),
            key="selected_node",
        )
        node: TaskNode | None = chain.get_node(selected)
        if node:
            with st.container(border=True):
                render_node_detail(node)

    # 철학 문구 (결과 화면 필수)
    st.markdown("### 📌 이 결과를 읽는 방법")
    render_philosophy()

    # -----------------------------------------------------------------------
    # Node 교체 예시 (체인의 swappable Node를 자동으로 찾아 작동 — demo/LLM 공통)
    # -----------------------------------------------------------------------
    swap_target = next(
        (n for n in chain.nodes if n.is_swappable and n.swap_candidates), None
    )
    if swap_target is not None:
        st.divider()
        st.markdown("### 3️⃣ Node 교체 예시 (동일 Output Interface 유지)")

        if st.session_state.swapped and st.session_state.swap_before:
            before_name, before_out = st.session_state.swap_before
            after_name, after_out = st.session_state.swap_after
            situation = st.session_state.swap_situation or ""
        else:
            sc = swap_target.swap_candidates[0]
            before_name, before_out = swap_target.node_name, swap_target.output_name
            after_name = sc.candidate_name
            after_out = sc.output_name or swap_target.output_name
            situation = sc.when_to_use

        if situation:
            st.markdown(f"> 상황 변화 예시: *{situation}*")

        nid = swap_target.node_id
        cprev, cnext = st.columns(2)
        with cprev:
            st.markdown("**Before**")
            st.markdown(f"`{nid}` {before_name}  \n결과물(Output): **{before_out}**")
        with cnext:
            st.markdown("**After**")
            st.markdown(f"`{nid}` {after_name}  \n결과물(Output): **{after_out}**")

        if not st.session_state.swapped and st.button(
            "🔄 Node 교체 예시 실행", use_container_width=True
        ):
            sc = swap_target.swap_candidates[0]
            new_out = sc.output_name or swap_target.output_name
            # 교체 Node를 구성한다. 동일 Output Interface를 유지하므로
            # output_name/output_schema는 기존 Node 것을 그대로 가져온다.
            replacement = TaskNode(
                node_id=swap_target.node_id,
                node_name=sc.candidate_name,
                goal=f"'{sc.when_to_use}' 상황에 맞춰 동일한 결과물({new_out})을 생성한다.",
                required_inputs=list(swap_target.required_inputs),
                output_name=new_out,
                output_schema=dict(swap_target.output_schema),
                task_summary=swap_target.task_summary,
                done_condition=swap_target.done_condition,
                next_node_id=swap_target.next_node_id,
                is_swappable=True,
                swap_candidates=[
                    SwapCandidate(
                        candidate_name=swap_target.node_name,
                        when_to_use="원래 방식으로 되돌릴 때",
                        same_output_interface=True,
                        output_name=swap_target.output_name,
                    )
                ],
            )
            updated, impact = swap_node(chain, swap_target.node_id, replacement)
            st.session_state.chain = updated
            st.session_state.swapped = True
            st.session_state.swap_before = (swap_target.node_name, swap_target.output_name)
            st.session_state.swap_after = (sc.candidate_name, new_out)
            st.session_state.swap_situation = sc.when_to_use
            st.session_state.swap_impact = build_impact_text(impact)
            st.session_state.pending_select = swap_target.node_id
            st.rerun()

        if st.session_state.swapped:
            st.success("Node가 교체되었습니다. — 동일 Output Interface 유지로 뒤쪽 Chain은 그대로입니다.")
            st.code(st.session_state.swap_impact, language="text")

else:
    st.divider()
    st.caption(
        "👆 입력 후 **‘Task Chain 생성하기’** 를 누르면 여기에 Task Node Chain이 시각화됩니다. "
        "API Key가 없어도 Demo mode로 동작합니다."
    )

st.divider()
st.caption("TaskChainBuilder · AI Agent EXPO 제출용 MVP · Streamlit + Gemini (Demo mode 지원)")
