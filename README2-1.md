# 콘솔 가계부 (3파일 구성 · 2-1)

Python 3.10+ 표준 라이브러리만 사용하는 파일 기반 콘솔 가계부입니다.

## 실행 방법
- `update` 방식: 옵션 기반(`update -id <id> [-date ...] [-amount ...] ...`)
- 초기 카테고리: 저장 파일이 없으면 기본 카테고리(`food, transport, rent, utilities, etc`) 자동 생성

## 저장 파일 위치 및 형식
기본 경로: `./data` (`-data-dir`로 변경 가능)
- `transactions.jsonl`: 거래 내역
- `categories.jsonl`: 카테고리 목록
- `budgets.jsonl`: 월별 예산

## CSV 스키마 (UTF-8, 헤더 포함)
`date`, `type`(income/expense), `category`, `amount`(양수 정수), `memo`(선택), `tags`(쉼표 구분, 선택)
