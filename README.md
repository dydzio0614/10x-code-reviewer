# 10x Code Reviewer - Codex spec driven development implementation reviewer

Reusable GitHub composite action that stages and runs the bundled
`10x-impl-review-ci` Codex skill. The skill performs the implementation-review
workflow and returns Codex's final response directly; this action does not parse
or reshape that output.

This repository provides the action and the bundled skill. Consuming
repositories still own workflow triggers, checkout strategy, project dependency
setup, permissions, and fork/secret policy.

10x-impl-review-ci skill (and this repo) is tuned for proprietary 10x-workflow framework for AI software development.
It assumes that new logical code changes live in context/changes/<change-id> folder 
and there is plan.md available in the same folder.

10x-impl-review-ci skill is made by https://przeprogramowani.pl/ (Marcin Czarkowski & Przemek Smyrdek)
and is allowed for public use.

## Usage

```yaml
name: Implementation review

on:
  pull_request:
    types: [opened, synchronize, reopened]

permissions:
  contents: write
  pull-requests: write
  statuses: write

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
          ref: ${{ github.event.pull_request.head.ref }}

      # Install the consuming repository's own toolchain here when the skill
      # should run plan-declared tests, lint, build, or typecheck commands.

      - id: impl-review
        uses: dydzio0614/10x-Code-Reviewer@0123456789abcdef0123456789abcdef01234567
        with:
          api-key: ${{ secrets.OPENAI_API_KEY }}
          github-token: ${{ secrets.GITHUB_TOKEN }}
```

Pin this action to a full commit SHA in production workflows. Tags such as
`@v1` are easier to read but can be moved, so they should be treated as a
convenience rather than the primary security posture.

Do not expose repository secrets to untrusted fork pull requests. If your
repository accepts fork PRs, gate this job according to your security policy.

## What The Action Owns

- Installs this action's Python dependency from `requirements.txt`.
- Copies `skills/10x-impl-review-ci` into `$HOME/.codex/skills/10x-impl-review-ci`.
- Runs `main.py`, which invokes Codex with the bundled skill and reference
  instructions.
- Exposes Codex's raw final response as the `output` action output.

## What The Consumer Owns

- Running on an appropriate PR event.
- Checking out the PR head with enough history for `origin/<base>...HEAD`.
- Installing the repository's project dependencies before this action runs.
- Granting write permissions if the skill should commit reports or post PR
  comments.
- Deciding whether downstream workflow steps gate on the generated report.

## Inputs

| Name | Required | Default | Description |
| --- | --- | --- | --- |
| `api-key` | yes | | OpenAI API key used by Codex. |
| `github-token` | yes | | Token exposed as `GH_TOKEN` and `GITHUB_TOKEN`. |
| `pr-number` | no | `${{ github.event.pull_request.number }}` | Pull request number. |
| `base-ref` | no | `${{ github.base_ref }}` | Pull request base ref. |
| `head-ref` | no | `${{ github.head_ref }}` | Pull request head ref. |
| `run-url` | no | Current Actions run URL | Run URL included in Codex context. |
| `prompt-extra` | no | | Extra caller instructions appended to the skill invocation. |
| `python` | no | `python3` | Python executable to use. |
| `codex-sandbox` | no | `workspace_write` | Sandbox mode requested from the Codex SDK. |

## Outputs

| Name | Description |
| --- | --- |
| `output` | Raw final response returned by Codex. |
| `report-path` | Newest `context/changes/*/reviews/impl-review*.md` file found after the run, if any. |

## Local Usage

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
OPENAI_API_KEY=... .venv/bin/python main.py
```

The local command expects to run from a checked-out PR workspace with the same
environment variables the action provides, such as `PR_NUMBER`,
`GITHUB_BASE_REF`, `GITHUB_HEAD_REF`, `GITHUB_TOKEN`, and `GH_TOKEN`.
