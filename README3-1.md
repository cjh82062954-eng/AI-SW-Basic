# 3-1 클라우드에 내 작업 공간 만들고 AI 붙여 보기

서울 리전(`ap-northeast-2`)에서 IAM 사용자 접속, EC2 `t3.micro`, Nginx 응답, Python 표준 라이브러리 AI API 호출, 자원 정리 및 CloudTrail 확인을 진행했습니다.

## 구성 파일
- `call_once.py`: 환경변수(`AI_API_KEY`) 기반 AI API 호출 스크립트
- `docs/run-log.md`: 실행 기록
- `docs/cleanup-checklist.md`: 자원 점검 및 정리 체크리스트
- `docs/troubleshooting.md`: 오류 및 조치 기록

## 결과 캡처
| 구분 | 이미지 | 확인 포인트 |
| :--- | :--- | :--- |
| IAM 콘솔 및 리전 | `![IAM 콘솔](assets/01-iam-region.png)` | 사용자명/계정 ID, `아시아 태평양(서울) ap-northeast-2` |
| 키 권한 및 SSH 접속 | `![SSH 접속](assets/02-ssh-access.png)` | 권한 제한, `hostname` / `whoami` 출력 |
| 웹 서버 응답 | `![웹 서버 응답](assets/03-nginx-200.png)` | `curl -I http://localhost`의 `HTTP/1.1 200 OK` 및 `Server` |
| AI API 호출 | `![AI API 호출](assets/04-ai-api.png)` | `printenv \| grep -c AI_API_KEY` (`1`), 상태 코드 및 응답 원문 |
| 자원 정리 및 CloudTrail | `![정리 및 CloudTrail](assets/05-cleanup-cloudtrail.png)` | 인스턴스 `종료됨`, 볼륨 `0`, `RunInstances`/`TerminateInstances` |
