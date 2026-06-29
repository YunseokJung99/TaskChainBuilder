"""Node 교체 로직.

이 프로젝트의 핵심 차별점: 특정 Node를 동일한 Output Interface를 유지하는
다른 Node로 교체하면, 뒤쪽 Chain은 수정 없이 그대로 작동한다.
"""

from __future__ import annotations

from typing import Tuple

from .chain_schema import TaskChain, TaskNode


def swap_node(
    chain: TaskChain,
    target_node_id: str,
    replacement_node: TaskNode,
) -> Tuple[TaskChain, dict]:
    """Chain의 한 Node를 교체하고, 교체 영향(impact)을 함께 반환한다.

    요구사항:
    - target node와 replacement node의 output_name이 같아야 downstream이 안전하다.
    - output_name이 다르면 downstream chain이 깨질 수 있다는 경고를 표시한다.
    - next_node_id는 명시적으로 바꾸지 않는 한 보존한다.
    - 갱신된 chain과 impact summary를 반환한다.
    """
    updated = chain.model_copy(deep=True)

    target = updated.get_node(target_node_id)
    if target is None:
        raise ValueError(f"교체 대상 Node를 찾을 수 없습니다: {target_node_id}")

    old_output = target.output_name
    new_output = replacement_node.output_name
    interface_preserved = old_output == new_output

    # next_node_id 보존: 교체 Node가 명시하지 않았으면 기존 연결을 유지한다.
    preserved_next = replacement_node.next_node_id or target.next_node_id

    # 다음 Node 정보 (downstream 영향 설명용)
    next_node = updated.get_node(preserved_next) if preserved_next else None

    # 실제 교체 수행
    idx = updated.nodes.index(target)
    new_node = replacement_node.model_copy(deep=True)
    new_node.node_id = target.node_id
    new_node.next_node_id = preserved_next
    updated.nodes[idx] = new_node

    impact = {
        "target_node_id": target_node_id,
        "before_name": target.node_name,
        "before_output": old_output,
        "after_name": new_node.node_name,
        "after_output": new_output,
        "interface_preserved": interface_preserved,
        "next_node_id": preserved_next,
        "next_node_name": next_node.node_name if next_node else None,
        "next_node_input_ok": (
            interface_preserved
            and next_node is not None
            and old_output in next_node.required_inputs
        ),
    }
    return updated, impact


def build_impact_text(impact: dict, lang: str = "ko") -> str:
    """교체 결과를 사용자에게 보여줄 설명 문구로 만든다."""
    nid = impact["target_node_id"]
    before = impact["before_name"]
    after = impact["after_name"]
    out = impact["after_output"]
    next_name = impact["next_node_name"]

    if impact["interface_preserved"]:
        lines = [
            f"Node {nid} 이(가) 교체되었습니다.",
            "",
            f"Before:  {before}  (Output: {impact['before_output']})",
            f"After :  {after}  (Output: {impact['after_output']})",
            "",
            "Chain Impact:",
            f"- Node {nid} 은(는) 교체되었습니다.",
            f"- Output Interface는 {out} 으로 유지됩니다.",
        ]
        if next_name:
            lines.append(
                f"- {next_name} 은(는) {out} 을(를) 입력으로 받기 때문에 수정 없이 유지됩니다."
            )
        lines += [
            "",
            "Why the chain still works:",
            f"Both nodes output the same interface: {out}.",
        ]
        if next_name:
            lines.append(
                f"Therefore {next_name} can still use {out} as input without modification."
            )
    else:
        lines = [
            f"⚠️ 경고: Output Interface가 변경되었습니다 "
            f"({impact['before_output']} → {impact['after_output']}).",
            "downstream Chain이 깨질 수 있으므로 다음 Node들의 입력을 다시 확인해야 합니다.",
        ]
    return "\n".join(lines)
