"""Demo mode 데이터.

API Key가 없거나 LLM 호출이 실패해도 과제 시연이 가능하도록
"첫 자취방 입주 프로젝트"의 7개 Node Chain과 Node 교체 후보를 미리 정의한다.
"""

from __future__ import annotations

from typing import Any, Dict

# 메인 화면 "첫 자취방 입주 예시 불러오기" 버튼이 채우는 입력값
EXAMPLE_INPUT: Dict[str, str] = {
    "project_goal": (
        "첫 자취방 입주를 실수 없이 완료하고, 하자/보증금/공과금/인터넷 세팅 관련 "
        "리스크를 줄인다."
    ),
    "concept_summary": (
        "혼자 사는 사회초년생이 처음 자취방에 입주할 때 계약 조건, 하자 점검, 집주인 연락, "
        "인터넷 설치, 공과금 확인, 전입신고 등 여러 단계를 혼자 처리해야 한다. 기존 "
        "체크리스트는 할 일을 나열해주지만 각 작업의 입력과 출력, 완료 기준, 다음 작업과의 "
        "연결 관계가 명확하지 않아 사용자가 전체 흐름을 계속 머릿속으로 관리해야 한다."
    ),
    "primary_input": (
        "입주일 2026년 7월 20일, 원룸 월세 계약, 보증금 1000만 원, 월세 60만 원, 관리비 별도, "
        "옵션: 에어컨/세탁기/냉장고, 인터넷 미설치, 입주 전 하자 점검 필요, 현재 본가에서 "
        "처음 독립하는 상황."
    ),
    "final_output": (
        "입주 전 체크리스트, 하자 점검표, 집주인 연락 문구, 인터넷/공과금 세팅 계획, "
        "입주 당일 실행표, 캘린더 등록용 일정."
    ),
}


# 첫 자취방 입주 프로젝트의 기본 7-Node Chain (fallback demo chain)
DEMO_CHAIN: Dict[str, Any] = {
    "project_title": "첫 자취방 입주 프로젝트",
    "project_goal": EXAMPLE_INPUT["project_goal"],
    "concept_summary": EXAMPLE_INPUT["concept_summary"],
    "primary_input_summary": EXAMPLE_INPUT["primary_input"],
    "final_output_summary": EXAMPLE_INPUT["final_output"],
    "chain_summary": (
        "입주 정보를 구조화(MoveInContext)한 뒤 리스크를 식별하고, 점검 → 하자 리포트 → "
        "집주인 연락 → 생활 인프라 세팅 → 입주 당일 실행 계획으로 이어지는 7개 Node Chain. "
        "각 Node의 Output이 다음 Node의 Input으로 연결된다."
    ),
    "nodes": [
        {
            "node_id": "N1",
            "node_name": "MoveInContext 생성",
            "goal": "계약서와 입주 조건을 다음 단계에서 사용할 수 있는 구조화 데이터로 변환한다.",
            "required_inputs": [
                "계약서 내용", "입주일", "주소", "계약 유형", "보증금",
                "월세", "관리비 조건", "옵션 목록", "인터넷 설치 여부",
            ],
            "output_name": "MoveInContext",
            "output_schema": {
                "move_in_date": "string",
                "contract_type": "string",
                "deposit": "number",
                "monthly_rent": "number",
                "maintenance_fee": "string",
                "options": ["string"],
                "internet_status": "string",
                "unknown_items": ["string"],
            },
            "task_summary": "사용자가 제공한 입주 정보를 추출해 날짜, 비용, 옵션, 미확인 항목을 표준화된 구조로 정리한다.",
            "done_condition": "다음 Node가 주소, 날짜, 비용, 옵션, 미확인 항목을 다시 해석하지 않고 바로 참조할 수 있으면 완료.",
            "next_node_id": "N2",
            "is_swappable": False,
            "swap_candidates": [],
        },
        {
            "node_id": "N2",
            "node_name": "RiskRegister 생성",
            "goal": "입주 과정에서 놓치면 손해가 되거나 불편이 발생하는 항목을 식별한다.",
            "required_inputs": ["MoveInContext"],
            "output_name": "RiskRegister",
            "output_schema": {
                "risks": [
                    {
                        "risk_id": "string",
                        "category": "string",
                        "issue": "string",
                        "impact": "string",
                        "priority": "High | Medium | Low",
                        "next_action": "string",
                    }
                ]
            },
            "task_summary": "계약 조건, 옵션, 인터넷, 공과금, 하자, 행정 처리 측면에서 리스크를 추출하고 우선순위를 부여한다.",
            "done_condition": "각 리스크에 영향도와 후속 조치가 붙어 있으면 완료.",
            "next_node_id": "N3",
            "is_swappable": False,
            "swap_candidates": [],
        },
        {
            "node_id": "N3",
            "node_name": "InspectionChecklist 생성",
            "goal": "입주 당일 확인해야 할 하자 항목을 촬영 가능한 체크리스트로 변환한다.",
            "required_inputs": ["MoveInContext", "RiskRegister"],
            "output_name": "InspectionChecklist",
            "output_schema": {
                "items": [
                    {
                        "area": "string",
                        "check_item": "string",
                        "photo_required": "boolean",
                        "priority": "High | Medium | Low",
                        "note_field": "string",
                    }
                ]
            },
            "task_summary": "벽, 바닥, 창문, 수도, 전기, 보일러, 옵션 가전 등 점검 항목을 사진 기록이 가능한 형태로 만든다.",
            "done_condition": "사용자가 입주 당일 그대로 들고 가서 체크할 수 있는 표가 완성되면 완료.",
            "next_node_id": "N4",
            "is_swappable": False,
            "swap_candidates": [],
        },
        {
            "node_id": "N4",
            "node_name": "DefectReport 생성",
            "goal": "실제 촬영 사진과 체크 결과를 집주인에게 전달 가능한 하자 리포트로 변환한다.",
            "required_inputs": ["InspectionChecklist", "사용자의 사진 및 메모"],
            "output_name": "DefectReport",
            "output_schema": {
                "defects": [
                    {
                        "defect_id": "string",
                        "location": "string",
                        "issue": "string",
                        "evidence": "string",
                        "severity": "High | Medium | Low",
                        "requested_action": "string",
                    }
                ]
            },
            "task_summary": "하자 위치, 증거 파일, 심각도, 요청사항을 정리한다.",
            "done_condition": "하자별 위치, 증거, 요청사항이 정리되어 다음 Node가 메시지를 작성할 수 있으면 완료.",
            "next_node_id": "N5",
            "is_swappable": False,
            "swap_candidates": [],
        },
        {
            "node_id": "N5",
            "node_name": "LandlordMessage 생성",
            "goal": "하자 리포트를 정중하고 명확한 집주인 연락 문구로 변환한다.",
            "required_inputs": ["DefectReport", "사용자가 원하는 말투"],
            "output_name": "LandlordMessage",
            "output_schema": {
                "message_title": "string",
                "message_body": "string",
                "attachments_to_include": ["string"],
                "follow_up_needed": "boolean",
            },
            "task_summary": "하자 내용을 감정적이지 않고 명확한 요청 문구로 바꾼다.",
            "done_condition": "사용자가 복사해서 바로 보낼 수 있는 메시지가 완성되면 완료.",
            "next_node_id": "N6",
            "is_swappable": False,
            "swap_candidates": [],
        },
        {
            "node_id": "N6",
            "node_name": "SetupTaskBlock 생성 (InternetSetupNode)",
            "goal": "입주 전후 세팅해야 할 생활 인프라 작업을 실행 가능한 단위로 정리한다.",
            "required_inputs": ["MoveInContext", "RiskRegister"],
            "output_name": "SetupTaskBlock",
            "output_schema": {
                "task_name": "string",
                "deadline": "string",
                "required_items": ["string"],
                "estimated_time": "string",
                "contact_target": "string | null",
                "next_action": "string",
            },
            "task_summary": "인터넷 설치, 공과금 확인, 가스 개통, 전입신고 등 입주 세팅 항목을 실행 블록으로 만든다.",
            "done_condition": "각 세팅 작업에 마감일, 준비물, 연락 대상, 다음 행동이 정리되면 완료.",
            "next_node_id": "N7",
            "is_swappable": True,
            "swap_candidates": [
                {
                    "candidate_name": "CleaningPlanNode",
                    "when_to_use": "인터넷이 이미 설치되어 있고, 대신 입주 청소를 직접 해야 하는 경우",
                    "same_output_interface": True,
                    "output_name": "SetupTaskBlock",
                }
            ],
        },
        {
            "node_id": "N7",
            "node_name": "MoveInDayPlan 생성",
            "goal": "앞선 모든 산출물을 입주 당일 시간순 실행 계획으로 변환한다.",
            "required_inputs": [
                "MoveInContext", "InspectionChecklist", "DefectReport",
                "LandlordMessage", "SetupTaskBlock",
            ],
            "output_name": "MoveInDayPlan",
            "output_schema": {
                "timeline": [
                    {
                        "time": "string",
                        "action": "string",
                        "required_input": "string",
                        "expected_output": "string",
                        "note": "string",
                    }
                ]
            },
            "task_summary": "입주 당일 해야 할 일을 시간순으로 정렬하고, 각 행동의 입력과 예상 산출물을 연결한다.",
            "done_condition": "사용자가 입주 당일 순서대로 실행할 수 있는 일정표가 완성되면 완료.",
            "next_node_id": None,
            "is_swappable": False,
            "swap_candidates": [],
        },
    ],
    "final_output_package": {
        "description": "입주 전부터 입주 당일까지 바로 실행 가능한 산출물 모음",
        "included_outputs": [
            "MoveInContext", "RiskRegister", "InspectionChecklist", "DefectReport",
            "LandlordMessage", "SetupTaskBlock", "MoveInDayPlan",
        ],
    },
}


# Node 교체 예시: N6의 InternetSetupNode -> CleaningPlanNode
# 두 Node 모두 Output이 SetupTaskBlock이므로 N7(MoveInDayPlan)은 수정 없이 유지된다.
CLEANING_PLAN_NODE: Dict[str, Any] = {
    "node_id": "N6",
    "node_name": "CleaningPlanNode",
    "goal": "입주 당일 제한된 시간 안에 청소를 끝낼 수 있도록 청소 순서와 준비물을 정리한다.",
    "required_inputs": ["MoveInContext", "RiskRegister"],
    "output_name": "SetupTaskBlock",
    "output_schema": {
        "task_name": "string",
        "deadline": "string",
        "required_items": ["string"],
        "estimated_time": "string",
        "contact_target": "string | null",
        "next_action": "string",
    },
    "task_summary": "하자 사진 촬영을 방해하지 않는 순서로 청소 동선을 설계하고 필요한 청소용품과 예상 소요 시간을 정리한다.",
    "done_condition": "입주 당일 바로 따라 할 수 있는 청소 실행 블록이 완성되면 완료.",
    "next_node_id": "N7",
    "is_swappable": True,
    "swap_candidates": [
        {
            "candidate_name": "InternetSetupNode",
            "when_to_use": "인터넷이 아직 설치되지 않아 통신 세팅이 필요한 경우",
            "same_output_interface": True,
            "output_name": "SetupTaskBlock",
        }
    ],
}


def get_demo_chain() -> Dict[str, Any]:
    """기본 demo chain의 깊은 복사본을 반환한다."""
    import copy

    return copy.deepcopy(DEMO_CHAIN)


def get_cleaning_plan_node() -> Dict[str, Any]:
    """N6 교체용 CleaningPlanNode의 깊은 복사본을 반환한다."""
    import copy

    return copy.deepcopy(CLEANING_PLAN_NODE)
