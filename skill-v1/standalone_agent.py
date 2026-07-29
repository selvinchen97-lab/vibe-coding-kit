"""Standalone Skill recognition tester for the skill-v1 workflow.

This file is intentionally narrow. It does not run generated skills, browse the
web, or expose a shell tool to a remote model. Its job is to answer one question:
can an agent discover a skill under skill-build/, read its SKILL.md, and route a
user request to the correct skill?

Typical use from the repository root:

    export DEEPSEEK_API_KEY="..."
    uv run --with langchain --with langchain-core --with langchain-deepseek \
      --with pyyaml --with python-dotenv \
      python skill-v1/standalone_agent.py \
      "请抓取最新百度新闻并输出标准报告"
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

import yaml


SKILL_ROOT = Path(__file__).resolve().parent
DEFAULT_SKILLS_DIR = SKILL_ROOT / "skill-build"


def scan_skills(skills_dir: Path = DEFAULT_SKILLS_DIR) -> str:
    """Return an XML snapshot of generated skills under skill-build/.

    The snapshot is the only routing metadata the model sees before it decides
    whether to read a specific SKILL.md.
    """
    skills_dir = skills_dir.resolve()
    if not skills_dir.exists():
        skills_dir.mkdir(parents=True)
        return "<available_skills>\n</available_skills>"

    skills = []
    for skill_md in sorted(skills_dir.rglob("SKILL.md")):
        try:
            content = skill_md.read_text(encoding="utf-8")
            if not content.startswith("---"):
                continue
            parts = content.split("---", 2)
            if len(parts) < 3:
                continue
            meta = yaml.safe_load(parts[1]) or {}
            rel_path = skill_md.relative_to(SKILL_ROOT)
            skills.append(
                {
                    "name": meta.get("name", skill_md.parent.name),
                    "description": meta.get("description", ""),
                    "location": str(rel_path),
                }
            )
        except Exception as exc:
            print(f"Error scanning {skill_md}: {exc}")

    lines = ["<available_skills>"]
    for skill in skills:
        lines.extend(
            [
                "  <skill>",
                f"    <name>{skill['name']}</name>",
                f"    <description>{skill['description']}</description>",
                f"    <location>{skill['location']}</location>",
                "  </skill>",
            ]
        )
    lines.append("</available_skills>")
    print(f"Skills snapshot: {len(skills)} skills found")
    return "\n".join(lines)


def build_system_prompt(skills_snapshot: str) -> str:
    """Build the routing-test system prompt.

    The model must read the selected SKILL.md before it claims a skill should
    activate. This catches weak frontmatter and missing workflow instructions.
    """
    return f"""你是 skill-v1 的只读功能测试 Agent。

## 可用 Skill
{skills_snapshot}

## 测试目标
判断用户请求是否应该激活某个 `skill-build/` 下的 Skill。

## 必须遵守
1. 如果你认为某个 Skill 可能匹配，必须先调用 `read_file` 读取该 Skill 的 `SKILL.md`。
2. 不要执行命令，不要联网，不要假装已经运行脚本。
3. 只输出路由判断：是否激活、触发依据、读取的 Skill 文件、建议的下一步命令或脚本。
4. 如果没有合适 Skill，明确说明不应激活任何 Skill。
"""


def create_read_file_tool():
    """Create read-only file access after LangChain dependencies are available."""
    from typing import Type

    from langchain_core.tools import BaseTool
    from pydantic import BaseModel, Field

    class ReadFileInput(BaseModel):
        file_path: str = Field(description="Path relative to skill-v1, such as skill-build/example/SKILL.md")

    class ReadFileTool(BaseTool):
        """Read-only file access limited to the skill-v1 directory."""

        name: str = "read_file"
        description: str = "Read a file under skill-v1. Use this to inspect a generated skill's SKILL.md."
        args_schema: Type[BaseModel] = ReadFileInput
        root_dir: str = str(SKILL_ROOT)

        def _run(self, file_path: str) -> str:
            root = Path(self.root_dir).resolve()
            normalized = file_path.replace("\\", "/").lstrip("./")
            full_path = (root / normalized).resolve()

            if not str(full_path).startswith(str(root)):
                return "Access denied: path escapes skill-v1"
            if not full_path.exists():
                return f"File not found: {file_path}"
            if not full_path.is_file():
                return f"Not a file: {file_path}"

            content = full_path.read_text(encoding="utf-8")
            if len(content) > 12000:
                return content[:12000] + "\n...[truncated]"
            return content

    return ReadFileTool()


def initialize_agent(
    api_key: str,
    *,
    base_url: str = "https://api.deepseek.com",
    model: str = "deepseek-chat",
    skills_dir: Path = DEFAULT_SKILLS_DIR,
):
    """Create the read-only routing-test agent."""
    from langchain.agents import create_agent
    from langchain_deepseek import ChatDeepSeek

    skills_snapshot = scan_skills(skills_dir)
    llm = ChatDeepSeek(
        model=model,
        api_key=api_key,
        base_url=base_url,
        temperature=0,
        streaming=False,
        timeout=120,
        max_retries=1,
    )
    return create_agent(
        model=llm,
        tools=[create_read_file_tool()],
        system_prompt=build_system_prompt(skills_snapshot),
    )


def check_request(agent, request: str) -> str:
    """Ask the agent whether a user request should activate a generated skill."""
    from langchain_core.messages import HumanMessage

    result = agent.invoke(
        {
            "messages": [
                HumanMessage(
                    content=(
                        "用户原始请求："
                        f"{request}\n\n"
                        "请判断是否应该激活某个 Skill。必须先读取匹配 Skill 的 SKILL.md。"
                    )
                )
            ]
        }
    )
    messages = result.get("messages", [])
    for message in reversed(messages):
        if getattr(message, "type", "") == "ai" and getattr(message, "content", ""):
            return message.content
    return "No response generated."


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a read-only Skill recognition test.")
    parser.add_argument("request", help="User request to test against generated skills")
    parser.add_argument("--skills-dir", default=str(DEFAULT_SKILLS_DIR), help="Generated skills directory")
    parser.add_argument("--model", default="deepseek-chat", help="DeepSeek model name")
    parser.add_argument("--base-url", default="https://api.deepseek.com", help="DeepSeek-compatible API base URL")
    return parser.parse_args()


def main() -> int:
    from dotenv import load_dotenv

    load_dotenv()
    args = parse_args()
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        print("DEEPSEEK_API_KEY is not set.")
        return 2

    agent = initialize_agent(
        api_key,
        base_url=args.base_url,
        model=args.model,
        skills_dir=Path(args.skills_dir),
    )
    print(check_request(agent, args.request))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
