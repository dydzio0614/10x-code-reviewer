"""Run the bundled implementation-review skill with Codex."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from openai_codex import Codex, Sandbox, SkillInput, TextInput


ACTION_ROOT = Path(__file__).resolve().parent
SKILL_DIR = ACTION_ROOT / "skills" / "10x-impl-review-ci"


def build_prompt(extra_prompt: str = "") -> str:
    context = {
        "PR_NUMBER": os.getenv("PR_NUMBER", ""),
        "GITHUB_REPOSITORY": os.getenv("GITHUB_REPOSITORY", ""),
        "GITHUB_BASE_REF": os.getenv("GITHUB_BASE_REF", ""),
        "GITHUB_HEAD_REF": os.getenv("GITHUB_HEAD_REF", ""),
        "GITHUB_RUN_URL": os.getenv("GITHUB_RUN_URL", ""),
    }

    context_lines = "\n".join(
        f"- {name}: {value or '(unset)'}" for name, value in context.items()
    )

    return f"""You are running non-interactively inside GitHub Actions on a pull request.
Use the attached skill as the governing workflow and return your final
response directly. Do not wrap the response in JSON and do not conform to any
separate output schema.

Runtime context:
{context_lines}

Additional caller instructions:
{extra_prompt or "(none)"}
"""


def run_skill(extra_prompt: str = "") -> str:
    with Codex() as codex:
        if api_key := os.getenv("OPENAI_API_KEY"):
            codex.login_api_key(api_key)

        thread = codex.thread_start(ephemeral=True, sandbox=Sandbox.workspace_write)
        prompt = build_prompt(extra_prompt)
        result = thread.run(
            [
                SkillInput(
                    name="10x-impl-review-ci",
                    path=str(SKILL_DIR),
                ),
                TextInput(prompt),
            ],
            cwd=os.getcwd(),
            sandbox=Sandbox.workspace_write,
        )

    if not result.final_response:
        raise RuntimeError("Codex returned no response")
    return result.final_response


def main() -> None:
    try:
        extra_prompt = sys.stdin.read()
        print(run_skill(extra_prompt))
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
