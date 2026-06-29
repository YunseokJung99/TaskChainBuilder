"""Streamlit UI 렌더링 헬퍼.

Chain 시각화(세로 카드 + 화살표), Node 상세 패널, 철학 안내 문구 등을 그린다.
"""

from __future__ import annotations

import json
import html
from typing import Optional

import streamlit as st

from .chain_schema import TaskChain, TaskNode

# 결과 화면에 반드시 들어가는 철학 문구 (한국어 UI)
PHILOSOPHY_KO = """이 결과는 단순 할 일 목록이 아닙니다.
각 Node는 명확한 Input과 Output을 가집니다.
필요한 Input만 준비되면 해당 Node를 독립적으로 실행할 수 있습니다.
이전 Node의 Output은 다음 Node의 Input으로 연결됩니다.
상황이 바뀌면 동일한 Output Interface를 유지하는 다른 Node로 교체할 수 있습니다."""


def inject_css() -> None:
    """카드형 Chain 시각화를 위한 CSS를 주입한다."""
    st.markdown(
        """
        <style>
        .tcb-hero {
            background: linear-gradient(135deg, #ea002c 0%, #ff6a00 100%);
            color: #fff; padding: 26px 30px; border-radius: 16px; margin-bottom: 8px;
        }
        .tcb-hero h1 { color:#fff; margin:0; font-size: 2.0rem; }
        .tcb-hero .lead { font-size: 1.05rem; margin-top: 8px; opacity: .95; }
        .tcb-hero .sub  { font-size: .92rem; margin-top: 4px; opacity: .85; }

        .tcb-node {
            border: 1px solid #e6e6e6; border-left: 6px solid #ea002c;
            border-radius: 12px; padding: 14px 18px; background: #ffffff;
            box-shadow: 0 1px 4px rgba(0,0,0,.06);
        }
        .tcb-node.swap { border-left-color: #ff8a00; }
        .tcb-node .nid {
            display:inline-block; background:#ea002c; color:#fff; font-weight:700;
            font-size:.78rem; padding:2px 9px; border-radius:20px; margin-right:8px;
        }
        .tcb-node.swap .nid { background:#ff8a00; }
        .tcb-node .nname { font-weight:700; font-size:1.05rem; color:#1a1a1a; }
        .tcb-node .out {
            margin-top:8px; font-size:.86rem; color:#444;
        }
        .tcb-node .out code {
            background:#fff1f0; color:#ea002c; padding:2px 7px; border-radius:6px;
            font-weight:600;
        }
        .tcb-node .swapbadge {
            float:right; background:#fff4e6; color:#ff8a00; font-size:.72rem;
            font-weight:700; padding:2px 8px; border-radius:20px; border:1px solid #ffd9a8;
        }
        .tcb-arrow { text-align:center; color:#ea002c; font-size:1.3rem; line-height:1; margin:2px 0; }
        .tcb-endcap {
            text-align:center; background:#1a1a1a; color:#fff; padding:10px;
            border-radius:10px; font-weight:700;
        }
        .tcb-startcap {
            text-align:center; background:#f0f2f6; color:#333; padding:10px;
            border-radius:10px; font-weight:700; border:1px dashed #bbb;
        }
        .tcb-philo {
            background:#f7f9fc; border:1px solid #e2e8f0; border-radius:12px;
            padding:16px 20px; font-size:.92rem; line-height:1.7; color:#2d3748;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero(app_name: str = "TaskChainBuilder") -> None:
    st.markdown(
        f"""
        <div class="tcb-hero">
            <h1>🔗 {app_name}</h1>
            <div class="lead">큰 프로젝트를 독립적인 Task Node Chain으로 변환하는 AI Agent</div>
            <div class="sub">할 일 목록이 아니라, 입력과 출력이 정의된 Task Node들의 Chain을 생성합니다.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _node_card_html(node: TaskNode, selected: bool = False) -> str:
    swap_cls = " swap" if node.is_swappable else ""
    swap_badge = '<span class="swapbadge">🔄 교체 가능</span>' if node.is_swappable else ""
    name = html.escape(node.node_name)
    out = html.escape(node.output_name)
    nid = html.escape(node.node_id)
    return (
        f'<div class="tcb-node{swap_cls}">'
        f'{swap_badge}'
        f'<span class="nid">{nid}</span>'
        f'<span class="nname">{name}</span>'
        f'<div class="out">Output: <code>{out}</code></div>'
        f"</div>"
    )


def render_chain_overview(chain: TaskChain) -> None:
    """Chain을 세로 카드 + 화살표로 시각화한다 (동작 화면 스크린샷용)."""
    st.markdown(
        f"#### ✅ Project compiled into **{len(chain.nodes)} Task Nodes**"
    )
    if chain.chain_summary:
        st.caption(chain.chain_summary)

    st.markdown('<div class="tcb-startcap">📥 Project Input</div>', unsafe_allow_html=True)
    st.markdown('<div class="tcb-arrow">↓</div>', unsafe_allow_html=True)

    for node in chain.nodes:
        st.markdown(_node_card_html(node), unsafe_allow_html=True)
        st.markdown('<div class="tcb-arrow">↓</div>', unsafe_allow_html=True)

    pkg = chain.final_output_package
    desc = html.escape(pkg.description or "Final Output Package")
    st.markdown(
        f'<div class="tcb-endcap">📦 Final Output Package<br>'
        f'<span style="font-weight:400;font-size:.85rem;opacity:.85">{desc}</span></div>',
        unsafe_allow_html=True,
    )


def _render_output_fields(schema: dict) -> None:
    """Output 구성을 비개발자도 읽을 수 있는 항목 리스트로 보여준다.

    schema는 {항목명: 형식 설명} 평평한 dict를 기대한다.
    혹시 중첩 구조(LLM이 그렇게 줄 경우)면 보기 좋게 풀어서 표시한다.
    원본(JSON)은 접이식으로 따로 제공한다.
    """
    if not schema:
        st.caption("형식 정보 없음")
        return

    for key, val in schema.items():
        if isinstance(val, (dict, list)):
            desc = json.dumps(val, ensure_ascii=False)
        else:
            desc = str(val)
        st.markdown(f"- **{key}** — {desc}")

    with st.expander("개발자용 원본(JSON) 보기"):
        st.code(json.dumps(schema, ensure_ascii=False, indent=2), language="json")


def render_node_detail(node: TaskNode) -> None:
    """선택된 Node의 상세 정보 패널."""
    badge = " 🔄" if node.is_swappable else ""
    st.markdown(f"### [{node.node_id}] {node.node_name}{badge}")

    st.markdown(f"**🎯 Goal**  \n{node.goal}")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**📥 필요한 입력 (Required Input)**")
        if node.required_inputs:
            for r in node.required_inputs:
                st.markdown(f"- {r}")
        else:
            st.caption("없음")
    with c2:
        st.markdown(f"**📤 결과물 (Output)**  \n**{node.output_name}**")

    st.markdown("**📦 결과물 구성 (이 Node가 만들어내는 항목)**")
    _render_output_fields(node.output_schema)

    st.markdown(f"**📝 Task Summary**  \n{node.task_summary}")
    st.markdown(f"**✔️ Done Condition**  \n{node.done_condition}")

    nxt = node.next_node_id if node.next_node_id else "없음 (마지막 Node)"
    st.markdown(f"**➡️ Next Node**  \n`{nxt}`")

    if node.is_swappable and node.swap_candidates:
        st.markdown("**🔄 교체 후보 (Swap Candidates)**")
        for sc in node.swap_candidates:
            same = "동일 ✅" if sc.same_output_interface else "다름 ⚠️"
            st.markdown(
                f"- **{sc.candidate_name}** → Output: `{sc.output_name}` "
                f"(Interface {same})  \n  · 사용 시점: {sc.when_to_use}"
            )


def render_philosophy() -> None:
    st.markdown(
        f'<div class="tcb-philo">{PHILOSOPHY_KO.replace(chr(10), "<br>")}</div>',
        unsafe_allow_html=True,
    )
