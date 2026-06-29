"""Demo mode 데이터.

API Key가 없거나 LLM 호출이 실패해도 과제 시연이 가능하도록
"첫 자취방 입주 프로젝트"의 7개 Node Chain과 Node 교체 후보를 미리 정의한다.

설계 원칙(일반 사용자 친화):
- output_name 은 사람이 바로 이해하는 한국어 명사구로 쓴다. (영어 snake_case 금지)
- output_schema 는 평평한 {한국어 항목명: 쉬운 형식 설명} 구조로 쓴다.
  (값은 "날짜", "금액(숫자)", "목록 — ...포함" 같은 비개발자용 설명)
- 이전 Node의 output_name 이 다음 Node의 required_inputs 에 그대로 등장해 연결을 보여준다.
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
        "입주 정보를 정리(입주 기본 정보)한 뒤 리스크를 찾아내고, 점검 → 하자 리포트 → "
        "집주인 연락 → 생활 인프라 세팅 → 입주 당일 실행 계획으로 이어지는 7개 Node Chain. "
        "각 Node의 결과물이 다음 Node의 입력으로 연결된다."
    ),
    "nodes": [
        {
            "node_id": "N1",
            "node_name": "입주 기본 정보 정리",
            "goal": "계약서와 입주 조건을 다음 단계에서 바로 쓸 수 있게 깔끔히 정리한다.",
            "required_inputs": [
                "계약서 내용", "입주일", "주소", "계약 유형", "보증금",
                "월세", "관리비 조건", "옵션 목록", "인터넷 설치 여부",
            ],
            "output_name": "입주 기본 정보",
            "output_schema": {
                "입주일": "날짜 (예: 2026-07-20)",
                "계약 유형": "텍스트 (예: 원룸 월세)",
                "보증금": "금액(숫자)",
                "월세": "금액(숫자)",
                "관리비": "텍스트 (예: 별도)",
                "옵션": "목록 (예: 에어컨, 세탁기, 냉장고)",
                "인터넷 상태": "텍스트 (예: 미설치)",
                "미확인 항목": "목록 — 추가로 확인이 필요한 사항",
            },
            "task_summary": "사용자가 제공한 입주 정보를 날짜, 비용, 옵션, 미확인 항목으로 나눠 표준 형태로 정리한다.",
            "done_condition": "다음 단계가 주소·날짜·비용·옵션·미확인 항목을 다시 해석하지 않고 바로 쓸 수 있으면 완료.",
            "next_node_id": "N2",
            "is_swappable": False,
            "swap_candidates": [],
        },
        {
            "node_id": "N2",
            "node_name": "리스크 목록 작성",
            "goal": "입주 과정에서 놓치면 손해가 되거나 불편이 생기는 항목을 찾아낸다.",
            "required_inputs": ["입주 기본 정보"],
            "output_name": "리스크 목록",
            "output_schema": {
                "리스크 항목들": "목록 — 각 리스크마다 분류·내용·영향·우선순위(상/중/하)·다음 행동 포함",
            },
            "task_summary": "계약 조건, 옵션, 인터넷, 공과금, 하자, 행정 처리 측면에서 리스크를 뽑고 우선순위를 매긴다.",
            "done_condition": "각 리스크에 영향과 후속 조치가 붙어 있으면 완료.",
            "next_node_id": "N3",
            "is_swappable": False,
            "swap_candidates": [],
        },
        {
            "node_id": "N3",
            "node_name": "하자 점검 체크리스트 생성",
            "goal": "입주 당일 확인할 하자 항목을 사진으로 기록 가능한 체크리스트로 만든다.",
            "required_inputs": ["입주 기본 정보", "리스크 목록"],
            "output_name": "하자 점검 체크리스트",
            "output_schema": {
                "점검 항목들": "목록 — 각 항목마다 위치·점검 내용·사진 필요 여부·우선순위·메모란 포함",
            },
            "task_summary": "벽, 바닥, 창문, 수도, 전기, 보일러, 옵션 가전 등 점검 항목을 사진 기록이 가능한 형태로 만든다.",
            "done_condition": "사용자가 입주 당일 그대로 들고 가서 체크할 수 있는 표가 완성되면 완료.",
            "next_node_id": "N4",
            "is_swappable": False,
            "swap_candidates": [],
        },
        {
            "node_id": "N4",
            "node_name": "하자 리포트 작성",
            "goal": "실제 촬영 사진과 점검 결과를 집주인에게 전달할 수 있는 하자 리포트로 정리한다.",
            "required_inputs": ["하자 점검 체크리스트", "사용자의 사진 및 메모"],
            "output_name": "하자 리포트",
            "output_schema": {
                "하자 목록": "목록 — 각 하자마다 위치·문제 내용·증거(사진)·심각도·요청 사항 포함",
            },
            "task_summary": "하자 위치, 증거 파일, 심각도, 요청사항을 정리한다.",
            "done_condition": "하자별 위치·증거·요청사항이 정리되어 다음 단계가 메시지를 작성할 수 있으면 완료.",
            "next_node_id": "N5",
            "is_swappable": False,
            "swap_candidates": [],
        },
        {
            "node_id": "N5",
            "node_name": "집주인 연락 문구 작성",
            "goal": "하자 리포트를 정중하고 명확한 집주인 연락 문구로 바꾼다.",
            "required_inputs": ["하자 리포트", "사용자가 원하는 말투"],
            "output_name": "집주인 연락 문구",
            "output_schema": {
                "메시지 제목": "텍스트",
                "메시지 본문": "텍스트 — 복사해서 바로 보낼 수 있는 연락 문구",
                "첨부할 자료": "목록",
                "추가 확인 필요": "예 / 아니오",
            },
            "task_summary": "하자 내용을 감정적이지 않고 명확한 요청 문구로 바꾼다.",
            "done_condition": "사용자가 복사해서 바로 보낼 수 있는 메시지가 완성되면 완료.",
            "next_node_id": "N6",
            "is_swappable": False,
            "swap_candidates": [],
        },
        {
            "node_id": "N6",
            "node_name": "생활 인프라 세팅 정리 (인터넷·공과금)",
            "goal": "입주 전후 세팅해야 할 생활 인프라 작업을 실행 가능한 단위로 정리한다.",
            "required_inputs": ["입주 기본 정보", "리스크 목록"],
            "output_name": "생활 인프라 세팅 작업",
            "output_schema": {
                "작업 이름": "텍스트",
                "마감일": "날짜",
                "준비물": "목록",
                "예상 소요 시간": "텍스트 (예: 1시간)",
                "연락 대상": "텍스트 (없으면 비움)",
                "다음 행동": "텍스트",
            },
            "task_summary": "인터넷 설치, 공과금 확인, 가스 개통, 전입신고 등 입주 세팅 항목을 실행 블록으로 만든다.",
            "done_condition": "각 세팅 작업에 마감일·준비물·연락 대상·다음 행동이 정리되면 완료.",
            "next_node_id": "N7",
            "is_swappable": True,
            "swap_candidates": [
                {
                    "candidate_name": "입주 청소 계획",
                    "when_to_use": "인터넷이 이미 설치되어 있고, 대신 입주 청소를 직접 해야 하는 경우",
                    "same_output_interface": True,
                    "output_name": "생활 인프라 세팅 작업",
                }
            ],
        },
        {
            "node_id": "N7",
            "node_name": "입주 당일 실행 계획 수립",
            "goal": "앞선 모든 결과물을 입주 당일 시간순 실행 계획으로 정리한다.",
            "required_inputs": [
                "입주 기본 정보", "하자 점검 체크리스트", "하자 리포트",
                "집주인 연락 문구", "생활 인프라 세팅 작업",
            ],
            "output_name": "입주 당일 실행 계획",
            "output_schema": {
                "시간순 실행표": "목록 — 각 시간대마다 할 일·필요한 입력·예상 결과·메모 포함",
            },
            "task_summary": "입주 당일 해야 할 일을 시간순으로 정렬하고, 각 행동의 입력과 예상 결과를 연결한다.",
            "done_condition": "사용자가 입주 당일 순서대로 따라 할 수 있는 일정표가 완성되면 완료.",
            "next_node_id": None,
            "is_swappable": False,
            "swap_candidates": [],
        },
    ],
    "final_output_package": {
        "description": "입주 전부터 입주 당일까지 바로 실행 가능한 결과물 모음",
        "included_outputs": [
            "입주 기본 정보", "리스크 목록", "하자 점검 체크리스트", "하자 리포트",
            "집주인 연락 문구", "생활 인프라 세팅 작업", "입주 당일 실행 계획",
        ],
    },
}


# Node 교체 예시: N6의 "생활 인프라 세팅 정리" → "입주 청소 계획"
# 두 Node 모두 결과물 이름이 "생활 인프라 세팅 작업"이므로 N7(입주 당일 실행 계획)은 수정 없이 유지된다.
CLEANING_PLAN_NODE: Dict[str, Any] = {
    "node_id": "N6",
    "node_name": "입주 청소 계획",
    "goal": "입주 당일 제한된 시간 안에 청소를 끝낼 수 있도록 청소 순서와 준비물을 정리한다.",
    "required_inputs": ["입주 기본 정보", "리스크 목록"],
    "output_name": "생활 인프라 세팅 작업",
    "output_schema": {
        "작업 이름": "텍스트",
        "마감일": "날짜",
        "준비물": "목록",
        "예상 소요 시간": "텍스트 (예: 1시간)",
        "연락 대상": "텍스트 (없으면 비움)",
        "다음 행동": "텍스트",
    },
    "task_summary": "하자 사진 촬영을 방해하지 않는 순서로 청소 동선을 짜고, 필요한 청소용품과 예상 소요 시간을 정리한다.",
    "done_condition": "입주 당일 바로 따라 할 수 있는 청소 실행 블록이 완성되면 완료.",
    "next_node_id": "N7",
    "is_swappable": True,
    "swap_candidates": [
        {
            "candidate_name": "생활 인프라 세팅 정리 (인터넷·공과금)",
            "when_to_use": "인터넷이 아직 설치되지 않아 통신·공과금 세팅이 필요한 경우",
            "same_output_interface": True,
            "output_name": "생활 인프라 세팅 작업",
        }
    ],
}


def get_demo_chain() -> Dict[str, Any]:
    """기본 demo chain의 깊은 복사본을 반환한다."""
    import copy

    return copy.deepcopy(DEMO_CHAIN)


def get_cleaning_plan_node() -> Dict[str, Any]:
    """N6 교체용 '입주 청소 계획' Node의 깊은 복사본을 반환한다."""
    import copy

    return copy.deepcopy(CLEANING_PLAN_NODE)
