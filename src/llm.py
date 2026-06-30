"""Google Gemini API 연동 및 Task Chain 생성.

GEMINI_API_KEY가 있으면 Gemini로 Chain을 생성하고, 없거나 실패하면 demo chain으로 fallback한다.
(OpenAI 버전 백업: backup/llm_openai.py)
"""

from __future__ import annotations

import json
import os
import re
from typing import Optional, Tuple

from .chain_schema import TaskChain, try_parse_chain
from .demo_data import get_demo_chain

SYSTEM_PROMPT = """You are TaskChainBuilder, an AI agent that converts large projects into modular task node chains.

You must not produce a simple to-do list.
You must produce a chain of independent Task Nodes.

Each Task Node must include:
- node_id
- node_name
- goal
- required_inputs
- output_name
- output_schema
- task_summary
- done_condition
- next_node_id
- is_swappable
- swap_candidates

The output of each node must become the input of one or more later nodes.
Input and output schemas are mandatory because they are the interfaces that allow nodes to be executed independently and swapped without breaking the chain.

When possible, create nodes that behave like functions:
Node(InputSchema) -> OutputSchema

The user should be able to focus only on the current node without thinking about the whole project.

You must emphasize:
1. Chain structure
2. Input/Output interface
3. Independent node execution
4. Node swapping
5. Same output interface preserving downstream nodes

Return valid JSON only. The JSON must match this shape:
{
  "project_title": "string",
  "project_goal": "string",
  "concept_summary": "string",
  "primary_input_summary": "string",
  "final_output_summary": "string",
  "chain_summary": "string",
  "nodes": [
    {
      "node_id": "string",
      "node_name": "string",
      "goal": "string",
      "required_inputs": ["string"],
      "output_name": "string",
      "output_schema": {},
      "task_summary": "string",
      "done_condition": "string",
      "next_node_id": "string | null",
      "is_swappable": true,
      "swap_candidates": [
        {
          "candidate_name": "string",
          "when_to_use": "string",
          "same_output_interface": true,
          "output_name": "string"
        }
      ]
    }
  ],
  "final_output_package": {
    "description": "string",
    "included_outputs": ["string"]
  }
}
IMPORTANT — write for NON-DEVELOPERS (projects may be everyday work tasks, not only coding):
- Write EVERYTHING in natural Korean: node_name, goal, task_summary, done_condition, AND output_name.
- output_name must be a short, human-friendly Korean noun phrase (e.g. "리스크 목록", "집주인 연락 문구"). NEVER use English snake_case or CamelCase like "contract_summary_and_key_info" or "RiskRegister".
- output_schema must be a FLAT object: each key is a Korean field label, each value is a short plain-Korean description of that field's content/format. Do NOT use developer type tokens like "string"/"number"/"boolean". Use everyday Korean such as "날짜", "금액(숫자)", "텍스트", "목록", "예 / 아니오", or "목록 — 각 항목마다 ...포함". No nested objects.
- required_inputs should reuse the EXACT Korean output_name of the previous node(s) when a node depends on an earlier node's result, so the chain connection is visible.
- Do NOT use a fixed number of nodes. Decide the node count from the project's real size and complexity: a small project may need only 3-4 nodes, a large one 10-15. Use as many as the work genuinely requires; never pad or force a preset count.
- Prefer a sequential chain where each node truly needs the previous node's output. Avoid splitting work into parallel, independent steps that don't feed each other.
Include at least one swappable node (is_swappable=true) with one swap_candidate that has the same output_name (same interface)."""


USER_PROMPT_TEMPLATE = """Project Goal:
{project_goal}

Concept Summary:
{concept_summary}

Primary Input:
{primary_input}

Final Output:
{final_output}

Convert this project into a modular Task Node Chain.
Do not return a simple checklist.
Each node must have a clear input/output interface.
The previous node's output should be used as the next node's input.
Include at least one swappable node and one swap candidate with the same output interface."""


def _api_key() -> str:
    return os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or ""


def has_api_key() -> bool:
    return bool(_api_key())


def _extract_json(text: str) -> Optional[dict]:
    """모델 응답 텍스트에서 JSON 객체를 추출한다."""
    text = text.strip()
    # ```json ... ``` 코드펜스 제거
    fence = re.search(r"```(?:json)?\s*(.*?)```", text, re.DOTALL)
    if fence:
        text = fence.group(1).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # 본문 중 첫 '{' 부터 마지막 '}' 까지 시도
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            return None
    return None


def generate_chain(
    project_goal: str,
    concept_summary: str,
    primary_input: str,
    final_output: str,
    force_demo: bool = False,
) -> Tuple[TaskChain, str]:
    """Task Chain을 생성한다.

    Args:
        force_demo: True면 API 키가 있어도 고정 demo chain을 반환한다.

    Returns:
        (chain, source) — source는 "llm", "demo(forced)", "demo(fallback)",
        "demo(no_key)" 중 하나.
    """
    if force_demo:
        return TaskChain.model_validate(get_demo_chain()), "demo(forced)"
    if not has_api_key():
        return TaskChain.model_validate(get_demo_chain()), "demo(no_key)"

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=_api_key())
        model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        user_prompt = USER_PROMPT_TEMPLATE.format(
            project_goal=project_goal,
            concept_summary=concept_summary,
            primary_input=primary_input,
            final_output=final_output,
        )
        resp = client.models.generate_content(
            model=model,
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                response_mime_type="application/json",
                temperature=0.4,
            ),
        )
        content = resp.text or ""
        data = _extract_json(content)
        chain = try_parse_chain(data) if data else None
        if chain and chain.nodes:
            return chain, "llm"
        # JSON 파싱 실패 → fallback demo chain
        return TaskChain.model_validate(get_demo_chain()), "demo(fallback)"
    except Exception:
        # API 오류 등 어떤 실패에도 정상 동작하도록 demo chain 반환
        return TaskChain.model_validate(get_demo_chain()), "demo(fallback)"
