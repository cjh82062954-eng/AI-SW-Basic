3-2_내가 만든 웹사이트를 인터넷에 올려 누구나 쓰게 하기

>기능 요구 사항
- [ ] IAM 최소 권한 정책(`iam-least-privilege-policy.json`) 정의
- [ ] Nginx 설치 및 웹 서비스 설정 스크립트(`setup-nginx.sh`) 구성
- [ ] 배포/동작 상태를 점검하는 검증 스크립트(`verify.sh`) 실행

>구성 파일
- `iam-least-privilege-policy.json`: 최소 권한 IAM 정책
- `setup-nginx.sh`: Nginx 설정 및 시작 스크립트
- `verify.sh`: 서비스 및 응답 검증 스크립트

>실행 방법
```bash
bash setup-nginx.sh
bash verify.sh
