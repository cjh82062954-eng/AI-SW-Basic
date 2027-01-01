#!/usr/bin/env python3
"""Git 변경 사항 기반 커밋 메시지 및 PR 초안 자동 생성 CLI."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from typing import Tuple


DEFAULT_API_URL = "https://api.openai.com/v1/chat/completions"
DEFAULT_MODEL = "gpt-4o-mini"
DEFAULT_TEMPERATURE = 0.2
DEFAULT_MAX_TOKENS = 800

SAFE_MAX_FILES = 10
SAFE_MAX_LINES = 200


def run_git(args: list[str], cwd: str) -> Tuple[int, str, str]:
    """Git 명령을 실행하고 (returncode, stdout, stderr)를 반환한다."""
    proc = subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def collect_git_changes(start_dir: str) -> Tuple[str, str, str, int]:
    """Git 루트, 브랜치, status, diff를 수집한다."""
    rc, root, err = run_git(["rev-parse", "--show-toplevel"], start_dir)
    if rc != 0 or not root:
        raise RuntimeError(f"Git 저장소 루트를 찾을 수 없습니다: {err or 'not a git repo'}")

    _, branch, _ = run_git(["rev-parse", "--abbrev-ref", "HEAD"], root)
    _, status_out, _ = run_git(["status", "--short"], root)
    _, diff_out, _ = run_git(["diff"], root)
    if not diff_out:
        _, diff_out, _ = run_git(["diff", "--cached"], root)

    changed_files = len([line for line in status_out.splitlines() if line.strip()])
    return root, branch or "detached", status_out, diff_out, changed_files  # type: ignore[return-value]


def apply_safe_mode(status_text: str, diff_text: str) -> Tuple[str, str]:
    """민감정보 마스킹 및 diff 파일/줄 수 제한을 적용한다."""
    patterns = [
        (re.compile(r"sk-[A-Za-z0-9_-]{16,}"), "[REDACTED_API_KEY]"),
        (re.compile(r"(?i)(api[_-]?key|token|secret|password)\s*[:=]\s*['\"]?[^\s'\"]+"), r"\1=[REDACTED]"),
        (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "[REDACTED_EMAIL]"),
    ]

    masked_status = status_text
    masked_diff = diff_text
    for pattern, repl in patterns:
        masked_status = pattern.sub(repl, masked_status)
        masked_diff = pattern.sub(repl, masked_diff)

    # 파일 수 제한 (diff --git 기준)
    sections = masked_diff.split("\ndiff --git ")
    if len(sections) > SAFE_MAX_FILES:
        kept = [sections[0]] + ["diff --git " + s for s in sections[1:SAFE_MAX_FILES]]
        masked_diff = "\n".join(kept) + f"\n[TRUNCATED: 최대 {SAFE_MAX_FILES}개 파일만 전송]"

    # 줄 수 제한
    lines = masked_diff.splitlines()
    if len(lines) > SAFE_MAX_LINES:
        masked_diff = "\n".join(lines[:SAFE_MAX_LINES]) + f"\n[TRUNCATED: 최대 {SAFE_MAX_LINES}줄만 전송]"

    return masked_status, masked_diff


def build_prompt(mode: str, branch: str, status_text: str, diff_text: str) -> Tuple[str, str]:
    """모드(commit/pr)에 맞는 시스템/유저 프롬프트를 구성한다."""
    if mode == "commit":
        system_prompt = (
            "당신은 시니어 개발자입니다. Git 변경 사항을 바탕으로 Conventional Commits 스타일의 "
            "커밋 메시지를 작성하세요. 첫 줄은 제목(50자 이내 권장, 최대 72자)으로 작성하고, "
            "본문에는 변경된 파일(1~3개) 또는 핵심 변경 사항(1~2개 불릿)을 간결하게 포함하세요."
        )
        user_prompt = (
            f"브랜치: {branch}\n"
            f"[git status]\n{status_text or '(없음)'}\n\n"
            f"[git diff]\n{diff_text or '(없음)'}\n\n"
            "출력 형식:\n"
            "<type>(optional scope): <제목>\n\n"
            "- <핵심 변경 요약>"
        )
        return system_prompt, user_prompt

    system_prompt = (
        "당신은 시니어 개발자입니다. Git 변경 사항을 바탕으로 Pull Request 제목과 본문을 작성하세요. "
        "반드시 아래 형식을 지키세요.\n"
        "TITLE: <80자 이내 한 줄 제목>\n"
        "## Why\n- <변경 배경>\n"
        "## What\n- <핵심 변경 사항>\n"
        "## How to Test\n- <테스트 방법>"
    )
    user_prompt = (
        f"브랜치: {branch}\n"
        f"[git status]\n{status_text or '(없음)'}\n\n"
        f"[git diff]\n{diff_text or '(없음)'}"
    )
    return system_prompt, user_prompt


def call_ai_api(
    api_key: str,
    api_url: str,
    model: str,
    temperature: float,
    max_tokens: int,
    system_prompt: str,
    user_prompt: str,
) -> str:
    """REST API로 Chat Completions를 1회 호출하고 텍스트를 반환한다."""
    payload = {
        "model": model,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        api_url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw_body = resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace") if exc.fp else ""
        raise RuntimeError(f"API HTTP 오류 ({exc.code}): {detail[:300]}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"네트워크 연결 오류: {exc.reason}") from exc
    except TimeoutError as exc:
        raise RuntimeError("API 요청 시간이 초과되었습니다.") from exc

    try:
        parsed = json.loads(raw_body)
        content = parsed["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"API 응답 파싱 실패: {raw_body[:300]}") from exc

    if not isinstance(content, str) or not content.strip():
        raise RuntimeError("API 응답이 비어 있습니다.")
    return content.strip()


def validate_and_polish_commit(text: str) -> str:
    """커밋 제목 길이(최대 72자) 및 본문 규칙을 검증·정리한다."""
    lines = [line.rstrip() for line in text.splitlines()]
    non_empty = [l for l in lines if l.strip()]
    if not non_empty:
        return "chore: update changes"

    subject = non_empty[0].strip()
    if len(subject) > 72:
        subject = subject[:69].rstrip() + "..."

    body_lines = [l for l in lines[1:] if l.strip()]
    if body_lines:
        return f"{subject}\n\n" + "\n".join(body_lines[:4])
    return subject


def validate_and_polish_pr(text: str) -> Tuple[str, str]:
    """PR 제목(최대 80자)과 Why/What/How to Test 섹션 구조를 검증·보완한다."""
    title = "feat: update changes"
    body = text.strip()

    lines = text.splitlines()
    if lines and lines[0].upper().startswith("TITLE:"):
        title = lines[0].split(":", 1)[1].strip() or title
        body = "\n".join(lines[1:]).strip()

    if len(title) > 80:
        title = title[:77].rstrip() + "..."

    for section in ("## Why", "## What", "## How to Test"):
        if section not in body:
            body += f"\n\n{section}\n- 변경 사항 검토 필요"

    return title, body


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AI 기반 Git 커밋/PR 초안 생성기")
    subparsers = parser.add_subparsers(dest="command", required=True)

    for cmd in ("commit", "pr"):
        sub = subparsers.add_parser(cmd, help=f"{cmd} 초안 생성")
        sub.add_argument("--model", default=DEFAULT_MODEL, help="사용할 모델명")
        sub.add_argument("--temperature", type=float, default=DEFAULT_TEMPERATURE, help="샘플링 온도")
        sub.add_argument("--max-tokens", type=int, default=DEFAULT_MAX_TOKENS, help="최대 출력 토큰")
        sub.add_argument("--safe-mode", action="store_true", help="민감정보 마스킹 및 diff 제한 활성화")

    return parser.parse_args()


def main() -> int:
    args = parse_args()

    api_key = os.environ.get("AI_API_KEY", "").strip()
    if not api_key:
        print("[ERROR] AI_API_KEY 환경변수가 설정되지 않았습니다.", file=sys.stderr)
        print('예) export AI_API_KEY="YOUR_KEY"', file=sys.stderr)
        return 1

    api_url = os.environ.get("AI_API_URL", DEFAULT_API_URL).strip() or DEFAULT_API_URL

    try:
        _, branch, status_text, diff_text, file_count = collect_git_changes(os.getcwd())
    except RuntimeError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    if not status_text and not diff_text:
        print("[INFO] 변경 사항이 없습니다. 커밋/PR 초안을 생성하지 않고 종료합니다.")
        return 0

    diff_lines = len(diff_text.splitlines()) if diff_text else 0
    print(f"[INFO] 현재 브랜치: {branch}")
    print(f"[INFO] Git status 수집 완료: {file_count}개 파일 변경 감지")
    print(f"[INFO] Git diff 수집 완료: {diff_lines}줄")

    if args.safe_mode:
        status_text, diff_text = apply_safe_mode(status_text, diff_text)
        print(f"[INFO] 안전 모드 활성화 (최대 {SAFE_MAX_FILES}개 파일, {SAFE_MAX_LINES}줄, 마스킹 적용)")

    system_prompt, user_prompt = build_prompt(args.command, branch, status_text, diff_text)

    print("[INFO] AI API 요청 중...")
    try:
        raw_output = call_ai_api(
            api_key=api_key,
            api_url=api_url,
            model=args.model,
            temperature=args.temperature,
            max_tokens=args.max_tokens,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )
    except RuntimeError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    api_calls = 1
    print(f"[DONE] 생성 완료 (API 호출 횟수: {api_calls})")

    if args.command == "commit":
        commit_msg = validate_and_polish_commit(raw_output)
        print("\n--- Commit Message ---")
        print(commit_msg)
        print("----------------------")
    else:
        pr_title, pr_body = validate_and_polish_pr(raw_output)
        print("\n--- PR Title ---")
        print(pr_title)
        print("\n--- PR Body ---")
        print(pr_body)
        print("----------------")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())


