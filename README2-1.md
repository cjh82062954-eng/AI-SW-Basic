
>실행 방법
- `update` 방식: 옵션 기반(`update -id <id> [-date ...] [-amount ...] ...`)
- 초기 카테고리: 저장 파일이 없으면 기본 카테고리(`food, transport, rent, utilities, etc`) 자동 생성

>저장 파일 위치 및 형식
기본 경로: `./data` (`-data-dir`로 변경 가능)
- `transactions.jsonl`: 거래 내역
- `categories.jsonl`: 카테고리 목록
- `budgets.jsonl`: 월별 예산

>실행 화면
-오류 출력(예시) 화면/add(거래 추가) 화면
<img width="643" height="253" alt="image" src="https://github.com/user-attachments/assets/a7bc009a-0de7-475f-be98-a71547bfcc9d" />
<img width="447" height="185" alt="image" src="https://github.com/user-attachments/assets/062a55a9-f636-4b0e-92f4-888acc63bc65" />

-list(거래 목록) 화면
<img width="948" height="89" alt="image" src="https://github.com/user-attachments/assets/01123c4a-6d95-43be-a352-089652eadebe" />

-category(카테고리 관리) 화면
<img width="684" height="285" alt="image" src="https://github.com/user-attachments/assets/2dbc24ec-bebc-49f2-b58b-2e52dd11f3b8" />

-budget + summary(예산 + 월별 요약) 화면
<img width="954" height="282" alt="image" src="https://github.com/user-attachments/assets/7ac67e24-60a0-428a-9c99-c66bea3608b3" />

>storage.py — 파일 영구 저장 및 스트리밍 I/O 계층
디스크와 직접 접촉하는 가장 아래쪽 인프라 계층입니다. 도메인 규칙(예산 초과 여부, 카테고리 교체 정책 등)은 알지 못하고 읽기·쓰기·직렬화·스트리밍만 담당합니다.
-핵심 역할
데이터 디렉터리(-data-dir, 기본 ./data) 및 파일 초기화(transactions.jsonl, categories.jsonl, budgets.jsonl).
JSONL 레코드 단위 읽기/추가/전체 교체(줄 단위 JSON이라 일부 라인 손상 시 격리·복구가 쉬움).
CSV 파일 읽기/쓰기(UTF-8, 헤더 검증 포함).
제너레이터 기반 스트리밍 스캔(yield로 한 줄씩 꺼내 대용량 파일에서도 메모리 급증을 방지).
-내부 동작 포인트
service.py가 넘긴 딕셔너리·레코드 구조를 json.dumps(..., ensure_ascii=False)로 저장하고, 읽을 때는 빈 줄·손상 라인 처리 정책에 따라 파싱합니다.
원자적 교체(임시 파일 작성 후 replace 등)를 적용하면 쓰기 도중 중단되어도 파일 전체가 날아가는 위험을 줄일 수 있습니다.
service.py → 규칙·정책 섹션
초기 카테고리 자동 생성(food, transport, rent, utilities, etc), 월별 집계/예산 계산, CSV import/export 검증 기준이 설명으로 바뀝니다.
storage.py → 저장소·스키마 섹션
JSONL 파일 3종(transactions.jsonl, categories.jsonl, budgets.jsonl)과 UTF-8 CSV 컬럼 규칙이 표로 정리됩니다.

>service.py — 비즈니스 로직, 검증, 집계, 공통 관심사 계층
CLI 입력을 곧바로 파일에 쓰지 않도록 가로채는 핵심 도메인 계층입니다.
-핵심 역할
입력·상태 검증: 날짜(YYYY-MM-DD), 거래 유형(income / expense), 금액(양수 정수), 존재하지 않는 카테고리 참조 등을 검사하고 커스텀 예외로 변환.
초기 정책: 저장 파일이 없을 때 기본 카테고리(food, transport, rent, utilities, etc) 자동 생성.
CRUD & 검색/요약: 거래 추가(add), 목록/조건 검색(search), 부분 수정(update -id ...), 삭제(delete), 월별 수입·지출·잔액·예산 대비 사용률·상위 카테고리(-top) 계산.
카테고리 관리 & CSV 연동: 카테고리 추가, 대체 카테고리 지정 삭제(remove ... -replace ...), CSV import/export 시 레코드 정규화 및 중복/오류 필터링.
데코레이터 적용: 로그 기록, 실행 시간 측정, 예외 변환 같은 공통 관심사를 핵심 계산 로직과 분리.
-내부 동작 포인트
storage.py의 스트리밍 제너레이터를 받아 필터 조건(-from, -to, -category, -tag, -q)을 적용한 뒤, 필요한 집계만 누적합니다.

>cli.py — 사용자 인터페이스 및 명령 라우팅 계층
터미널과 service.py를 잇는 진입점(Entrypoint)입니다. 계산이나 파일 포맷 세부 사항은 직접 다루지 않습니다.
-핵심 역할
단일 대시 옵션 파싱(-help, -data-dir, -limit, -month, -top 등) 및 하위 명령(add, list, search, summary, budget, category, update, delete, import, export) 분기.
add 명령의 대화형 입력 수집 및 update 등 옵션 기반 인자 전달.
service.py 반환값을 콘솔용 텍스트·표 형태로 출력하고, 커스텀 예외를 사용자 안내 메시지와 종료 코드로 변환.
-내부 동작 포인트
현재 저장소 구조에서는 cli/cli/cli.py, service/service/service.py, storage/storage/storage.py로 배치되어 있으므로, 실행 위치에 따라 PYTHONPATH나 모듈 경로를 맞춰야 import가 꼬이지 않습니다.
-옵션별 역할
help : 사용 가능한 명령어(add, list, search, summary 등)와 옵션 설명을 출력하고 종료합니다.
data-dir : <경로>	JSONL 저장 파일(transactions.jsonl, categories.jsonl, budgets.jsonl)이 있는 폴더 경로를 지정합니다. 생략하면 기본값(./data)을 씁니다.
limit : <개수>	list 조회 시 화면에 출력할 최대 거래 건수를 제한합니다.
month : <YYYY-MM>	집계·예산 설정·CSV 내보내기 등에서 기준이 되는 연-월을 지정합니다.
top : <개수>	summary 요약 시 지출(또는 항목) 금액이 큰 상위 N개 카테고리만 추려 보여줍니다.
list: 거래 내역 조회
search: 기간·카테고리·키워드 등 조건별 검색
summary: 월별 수입·지출·잔액 및 예산 대비 요약 집계
budget: 월별 예산 설정·조회
category: 카테고리 목록 조회·추가·삭제(대체 지정)
update: 기존 거래 일부 수정
delete: 기존 거래 삭제
import: CSV → JSONL 가져오기
export: JSONL → CSV 내보내기

1. 파일 기반 저장(JSONL/CSV) 영구 저장 및 CRUD·검색·요약·입출력
JSONL(줄 단위 JSON) 영구 저장: transactions.jsonl, categories.jsonl, budgets.jsonl처럼 레코드 한 건을 한 줄로 저장합니다. 전체 배열을 다시 파싱·직렬화하지 않아도 append/스트리밍 읽기가 쉽고, 한 줄이 손상되어도 나머지 라인을 복구하기 유리합니다.
-CRUD & 도메인 기능
CRUD: add(거래 생성), list/search(조회·필터링), update(옵션 기반 부분 수정), delete(ID 기준 삭제).
검색/요약: 기간(-from, -to), 유형(income/expense), 카테고리, 키워드, 태그 조건으로 필터링하고, 월별 수입·지출·잔액·예산 대비 사용률·상위 카테고리(-top)를 집계합니다.
CSV 입출력: UTF-8 헤더 포함 CSV를 읽어 검증 후 JSONL에 반영(import)하고, 조건에 맞는 거래를 CSV로 내보냅니다(export).

2. 클래스/모듈 구조화 및 계층별 책임
모델(데이터 구조): 거래·카테고리·예산 레코드의 필드와 기본값, 파싱/직렬화 형태를 정의합니다(표준 라이브러리 dataclasses나 dict/TypedDict로 구성 가능).
저장소(storage.py): 디스크 I/O 전담 계층입니다. 디렉터리/초기 파일 생성, JSONL 읽기·쓰기·교체, CSV 리더/라이터 처리를 담당하며 비즈니스 규칙은 갖지 않습니다.
서비스(service.py): 비즈니스 로직과 검증 계층입니다. 금액 양수 검사, 날짜 형식 검증, 초기 카테고리(food, transport, rent, utilities, etc) 자동 생성, 카테고리 교체 삭제(-replace), 월별 요약·예산 계산, 중복/오류 레코드 필터링을 수행합니다.
CLI(cli.py): 입출력 어댑터 계층입니다. 단일 대시 옵션 파싱, 대화형 입력(add), 명령 라우팅, 사용자 친화적 출력 및 종료 코드 반환만 담당합니다.

3. yield 기반 제너레이터 스트리밍 처리의 이유와 동작
이유: 파일 전체를 list로 한 번에 올리면 메모리 사용량이 급증하고 초기 응답이 늦어집니다. 제너레이터는 필요할 때 한 레코드씩 꺼내므로 대용량 JSONL/CSV에서도 메모리 상수 수준에 가깝게 유지할 수 있습니다.

4. 데코레이터로 공통 관심사(로그·예외·시간 측정)를 분리한 구조와 이유
구조: 서비스/저장소 핵심 메서드 밖에 @log_call, @measure_time, @handle_errors 같은 래퍼를 두고, functools.wraps로 원본 메타데이터(__name__, __doc__)를 보존합니다.
-이유
중복 제거: 모든 명령·메서드마다 try/except나 time.perf_counter()를 반복하지 않습니다.
관심사 분리: 비즈니스 로직은 "무엇을 계산·저장할지"만 남고, 로깅·성능 측정·도메인 예외 변환 정책은 한곳에서 일괄 수정할 수 있습니다.

5. 타입 힌트로 입출력 계약을 명확히 할 때의 이점과 예
이점: 함수 시그니처만 보고 허용 값(Literal["income", "expense"]), 결측 가능성(str | None), 반환 형태를 즉시 알 수 있고, 에디터 자동완성과 정적 검사(mypy/pyright)로 잘못된 인자 전달을 조기에 잡을 수 있습니다.



