"""Task Chain 데이터 모델 및 검증.

이 모듈은 TaskChainBuilder의 핵심 인터페이스를 정의한다.
각 Node는 함수처럼 Input/Output 인터페이스를 가지며, 이 스키마가 있기 때문에
Node를 독립적으로 실행/검증/교체할 수 있다.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, ValidationError


class SwapCandidate(BaseModel):
    """현재 Node를 교체할 수 있는 후보 Node."""

    candidate_name: str
    when_to_use: str = ""
    same_output_interface: bool = True
    output_name: str = ""


class TaskNode(BaseModel):
    """Chain을 구성하는 독립적인 Task Node.

    Node(InputSchema) -> OutputSchema 형태의 함수처럼 동작한다.
    """

    node_id: str
    node_name: str
    goal: str = ""
    required_inputs: List[str] = Field(default_factory=list)
    output_name: str = ""
    output_schema: Dict[str, Any] = Field(default_factory=dict)
    task_summary: str = ""
    done_condition: str = ""
    next_node_id: Optional[str] = None
    is_swappable: bool = False
    swap_candidates: List[SwapCandidate] = Field(default_factory=list)


class FinalOutputPackage(BaseModel):
    description: str = ""
    included_outputs: List[str] = Field(default_factory=list)


class TaskChain(BaseModel):
    """프로젝트 전체를 표현하는 Task Node Chain."""

    project_title: str = ""
    project_goal: str = ""
    concept_summary: str = ""
    primary_input_summary: str = ""
    final_output_summary: str = ""
    chain_summary: str = ""
    nodes: List[TaskNode] = Field(default_factory=list)
    final_output_package: FinalOutputPackage = Field(default_factory=FinalOutputPackage)

    def get_node(self, node_id: str) -> Optional[TaskNode]:
        for node in self.nodes:
            if node.node_id == node_id:
                return node
        return None


def parse_chain(data: Dict[str, Any]) -> TaskChain:
    """dict를 TaskChain으로 검증/변환한다. 실패 시 ValidationError를 던진다."""
    return TaskChain.model_validate(data)


def try_parse_chain(data: Dict[str, Any]) -> Optional[TaskChain]:
    """검증에 실패하면 None을 반환한다 (fallback 판단용)."""
    try:
        return parse_chain(data)
    except (ValidationError, TypeError):
        return None
