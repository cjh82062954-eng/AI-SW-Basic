import json
import os
import sys
import urllib.error
import urllib.request


def main() -> int:
    api_key = os.environ.get("AI_API_KEY", "").strip()
    if not api_key:
        print("ERROR: AI_API_KEY 환경변수가 설정되지 않았습니다.", file=sys.stderr)
        return 1

    prompt = "한 문장으로 자기소개를 써 주세요."
    model = os.environ.get("AI_MODEL", "gemini-2.5-flash")
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
    )

    payload = {
        "contents": [
            {
                "parts": [{"text": prompt}],
            }
        ]
    }

    req = urllib.request.Request(
        url=url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "User-Agent": "cloud-mission-client/1.0",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            status_code = resp.getcode()
            body = resp.read().decode("utf-8", errors="replace")
            print(f"HTTP_STATUS: {status_code}")
            print(body)
            return 0
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print(f"HTTP_STATUS: {e.code}", file=sys.stderr)
        print(body, file=sys.stderr)
        return 1
    except urllib.error.URLError as e:
        print(f"NETWORK_ERROR: {e.reason}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())



