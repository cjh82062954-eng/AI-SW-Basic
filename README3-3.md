>주요 기능
- 커밋 메시지 자동 생성 (`commit`)**: 변경 사항을 분석해 Conventional Commits(`feat`, `fix`, `docs`, `refactor`, `chore`) 형식으로 한국어 커밋 메시지를 생성합니다.
- PR 제목/본문 자동 생성 (`pr`)**: 현재 브랜치와 변경 사항을 바탕으로 PR 제목 및 `Why / What / How to Test` 구조의 본문 초안을 생성합니다.
- 안전 모드 (`--safe-mode`)**: 전송할 파일 수(최대 10개)와 diff 줄 수(최대 200줄)를 제한하고, API 키/토큰/이메일 등 민감정보 패턴을 마스킹합니다.
- 예외 및 종료 처리**: `AI_API_KEY` 미설정 시 안내 메시지를 출력하고 종료하며, 변경 사항이 없으면 불필요한 API 호출 없이 종료합니다.

>환경 설정
Python 3.9 이상과 Git이 설치된 환경에서 동작하며, 별도 외부 패키지 없이 표준 라이브러리(`subprocess`, `urllib`, `json`, `argparse`)만 사용합니다.

>Gemini API 사용 (기본값)
Google AI Studio에서 발급한 API 키(`AIza...`)를 환경변수로 설정합니다.

>커밋 메시지 자동 생성
<img width="1316" height="249" alt="image" src="https://github.com/user-attachments/assets/547c336b-26a8-45fc-9aae-af6c6f884c6d" />

>PR 제목/본문 자동 생성
<img width="1203" height="479" alt="image" src="https://github.com/user-attachments/assets/03a81e40-12f0-47e4-9ab9-6e0208fd1be3" />

>AI API Key 미설정/오류 상황
<img width="902" height="115" alt="image" src="https://github.com/user-attachments/assets/147f478c-0ebd-41ea-825d-299b51cd3d4b" />

>변경 사항이 없는 경우
<img width="906" height="135" alt="image" src="https://github.com/user-attachments/assets/4ba4a5df-23f9-42cb-a9d8-611c136d956a" />

>main3-3.py역할
Git 변경 사항(git status, git diff)을 읽어서 AI API로 커밋 메시지나 Pull Request(PR) 제목·본문 초안을 자동으로 만들어 주는 Python CLI 도구

-주요 역할과 동작 흐름
1.Git 상태 및 변경 사항 수집
git status --porcelain으로 변경된 파일 목록과 개수를 세고, git diff --cached + git diff로 실제 수정 내용을 합칩니다.
현재 브랜치 이름도 함께 조회해 PR 문맥에 반영합니다.

2.안전 모드 및 입력 축약 (--safe-mode)
파일 수와 diff 줄 수에 상한을 두어 토큰 폭주나 과도한 요청을 막습니다.
API 키, 토큰, 이메일 같은 민감정보 패턴을 마스킹한 뒤 프롬프트에 넣습니다.

3.다중 API 호출 및 응답 파싱
AI_API_URL과 모델 설정에 따라 Gemini generateContent REST API를 기본으로 호출하고, OpenAI 호환 엔드포인트로도 분기할 수 있게 구성되어 있습니다.
응답에서 커밋 메시지 또는 TITLE / ## Why / ## What / ## How to Test 구조의 PR 본문을 분리해 출력합니다.

4.예외·종료 처리
AI_API_KEY가 없으면 안내 메시지를 출력하고 종료합니다.
변경 사항이 없으면 불필요한 API 호출 없이 바로 끝냅니다.
HTTP 오류(401, 404, 429 등), 네트워크 오류, 타임아웃을 구분해 에러 로그를 남깁니다.

-대표 사용 형태
커밋 초안 생성: python3 main3-3.py commit --safe-mode
PR 초안 생성: python3 main3-3.py pr --safe-mode

1. AI API REST 연동 전체 흐름 (요청 구성 · 응답 처리 · 예외 대응)
요청 구성: 환경변수(AI_API_KEY, AI_API_URL)와 모델명을 읽어엔드포인트·인증 방식·JSON 페이로드를 맞춥니다. Gemini(generateContent)는 system_instruction, contents, generationConfig 구조와 쿼리/헤더 키 인증을 쓰고, OpenAI 호환 엔드포인트는 Authorization: Bearer 헤더와 messages 배열을 사용합니다. 표준 라이브러리 urllib.request.Request에 UTF-8 JSON 바이트와 타임아웃을 걸어 POST로 전송합니다.
응답 처리: HTTP 200 응답 본문을 UTF-8로 디코딩한 뒤 json.loads로 파싱하고, 공급자별 스키마(candidates[0].content.parts[0].text 또는 choices[0].message.content)에서 텍스트만 꺼내 공백을 정리합니다. 빈 응답이나 예상 밖 구조면 파싱 예외로 승격합니다.
예외 대응: 키 누락은 API 호출 전에 차단하고, HTTPError는 상태 코드(401, 404, 429 등)와 본문 일부를 담아 인증·모델명·할당량 문제를 구분하게 합니다. URLError와 TimeoutError는 네트워크 단절·지연으로 분리해 사용자 친화적 메시지와 비정상 종료 코드(1)를 반환합니다.

2. temperature, max_tokens 등 주요 파라미터가 품질에 미치는 영향
temperature (창의성/무작위성 제어): 낮을수록(예: 0.0~0.3) 확률이 높은 토큰을 일관되게 골라 템플릿 준수와 사실 반영이 안정적입니다. 커밋 메시지나 PR 초안처럼 형식이 중요한 작업에는 낮게 두고, 문구 변형이나 아이디어 확장이 필요할 때만 높입니다.
max_tokens / maxOutputTokens (출력 길이 상한): 생성 토큰의 상한을 정합니다. 너무 작으면 문장이나 ## How to Test 섹션이 중간에 잘리고, 너무 크면 불필요한 장황함이나 비용·지연 위험이 커집니다.
기타 파라미터(예: top_p, stop): 후보 누적 확률 제한이나 중단 시퀀스로 출력 범위를 추가로 조일 수 있지만, 실무에서는 temperature와 길이 제한을 먼저 고정한 뒤 필요할 때만 조정합니다.

3. git status, git diff 입력 연결과 자동화 흐름
명령 실행과 연결: subprocess.run(["git", ...], capture_output=True, text=True)로 셸을 거치지 않고 결과를 문자열로 받습니다. 변경 파일 수는 git status --porcelain, 변경 내용은 git diff --cached(스테이징)와 git diff(워킹트리)를 합쳐 수집합니다.
자동화 파이프라인: 브랜치/상태/diff 수집 → 빈 변경 조기 종료 → 안전 모드(파일 수·줄 수 제한, 키/이메일 마스킹) → 프롬프트 조립 → AI API 1회 호출 → 포맷 파싱 및 콘솔 출력 순서로 흐릅니다. 변경이 없는데도 API를 호출하는 낭비를 막고, 큰 diff를 그대로 보내 토큰 한도나 민감정보 유출이 나는 것을 방지합니다.

4. Commit / PR 양식과 변경 맥락을 담은 프롬프트 구성 원리
역할과 제약 분리 (system vs user): 시스템 프롬프트에는 출력 스키마(Conventional Commits, TITLE: + ## Why / ## What / ## How to Test, 코드블록·링크 금지)와 언어를 고정하고, 유저 프롬프트에는 브랜치명·파일 목록·축약된 diff 같은 변동 맥락만 넣습니다.
맥락 압축의 이유: 원시 diff 전체를 넣으면 노이즈가 커져 핵심 의도가 흐려지므로, 파일 요약과 핵심 변경 줄을 함께 줘서 "무엇이 왜 바뀌었는지"를 요약하게 유도합니다.

5. 실무 규칙 검증과 후처리(다듬기)의 이유와 방법
왜 필요한가: LLM은 프롬프트에 규칙을 적어도 제목 길이 초과, 섹션 누락, 마크다운 링크 섞임, diff에 없는 추측을 종종 만듭니다. 그대로 커밋·PR에 쓰면 리뷰 가독성이 떨어지고 자동화/문서화 파이프라인이 깨집니다.
어떻게 검증·다듬나:
구조 파싱 및 폴백: TITLE: 분리나 ## Why / ## What / ## How to Test 존재 여부를 검사하고 누락 시 기본 골격을 보완합니다.
길이·표현 점검: 커밋 제목 길이(권장 50자·최대 72자), PR 제목 길이(80자 이내), 불릿 여부, 민감정보/불필요한 링크 잔존 여부를 확인합니다.
사실 대조: 실제 git status에 없는 파일명이나 실행하지 않은 테스트 명령이 적혀 있으면 사람이 최종 수정한 뒤 커밋합니다.

