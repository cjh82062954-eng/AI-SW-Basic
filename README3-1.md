3-1 클라우드에 내 작업 공간 만들고 AI 붙여 보기

대전 리전(`ap-northeast-2`)에서 IAM 사용자 접속, EC2 `t3.micro`, Nginx 응답, Python 표준 라이브러리 AI API 호출, 자원 정리 및 CloudTrail 확인을 진행했습니다.

>구성 파일
- `call_once.py`: 환경변수(`AI_API_KEY`) 기반 AI API 호출 스크립트
- `docs/run-log.md`: 실행 기록
- `docs/cleanup-checklist.md`: 자원 점검 및 정리 체크리스트
- `docs/troubleshooting.md`: 오류 및 조치 기록

LocalStack을 사용해서 실행

>Loccalstack역할
-함수 호출마다 지역 변수와복귀 주소를 담는 스레드별 메모리 여역.호출 시 프레임 할당,반환 시 즉시 회수
>call_once.py역할
-여러 스레드가 와도 초기화 함수를 딱 한 번만 실행하고 완료를 동기화하는 장치.원자적 상태(미완료->진행 중->완료)와 대기로 중복 실행과 레이스르 막음.

>콘솔에 실습용 IAM 사용자로 접근한 것을 확인한 화면
<img width="390" height="103" alt="image" src="https://github.com/user-attachments/assets/9fd95e5f-b1e1-4c82-b07d-dafb71c73876" />

>인스턴스에 접속해 안이라는 것을 확인한 출력
<img width="603" height="123" alt="image" src="https://github.com/user-attachments/assets/fd588536-307b-433d-95e9-fc7da0ca94ee" />

>인스턴스 안에서 웹 서버가 응답한 출력
<img width="976" height="80" alt="image" src="https://github.com/user-attachments/assets/d85885eb-28f2-466a-8332-510f406ebe96" />

>AI API 를 한 번 호출해 응답을 받은 출력
<img width="871" height="126" alt="image" src="https://github.com/user-attachments/assets/ffe23617-48af-472a-883d-8922edded0af" />

>정리한 뒤 조회해 남은 자원을 확인한 화면
<img width="918" height="82" alt="image" src="https://github.com/user-attachments/assets/436febfd-4707-417d-8c09-aa2e57af4474" />

>정리한 뒤 CloudTrail 이벤트 기록에서 자기 인스턴스의 생성과 종료 이벤트를 찾은 화면
<img width="1103" height="101" alt="image" src="https://github.com/user-attachments/assets/65d78a2e-e95f-43eb-9c87-71b2e32f02de" />

>call_once.py역힐
-중복 실행 차단: 여러 스레드가 동시에 진입해도 콜백을 한 번만 수행합니다.
-초기화 완료 동기화(Happens-Before): 먼저 도착한 스레드가 초기화를 끝내기 전에 다른 스레드가 "초기화 끝남"으로 오인해 미완성 객체를 읽는 일을 막습니다.
-안전한 지연 초기화(Lazy Init): 전역 설정, DB 커넥션 풀, SDK 클라이언트, 싱글톤을 처음 필요한 시점에 안전하게 만들 때 씁니다. 

-조작별 생성 자원 구분(직접 생성 vs 동반 생성)
직접 생성: VPC, Subnet, Internet Gateway(IGW), Security Group, EC2 인스턴스(로컬 에뮬레이션에서는 localstack-test 컨테이너 등).
동반 생성: 루트 EBS 볼륨, ENI(네트워크 인터페이스), 기본 보안그룹(default) 참조.

-정리 전후 자원 목록 차이 표 작성
"누락 없음"은 정리 전·후 ID 목록과 개수를 대조해 판단합니다. 인스턴스는 terminated(또는 미존재), 잔여 EBS 볼륨 0, 커스텀 SG/VPC 제거 후 default만 남았는지 정리 전 / 생성 직후 / 삭제 후 표로 비교합니다.

-자원별 과금 시작·종료 시점 분리
EC2: running부터 terminated까지 컴퓨팅 과금(stop 시 컴퓨팅은 멈추나 연결 스토리지는 남을 수 있음).
EBS: 생성·할당 시점부터 삭제(delete) 완료 시점까지 용량 기준 과금.

Elastic IP(EIP): 할당 후 미연결 상태 등 정책 조건에 따라 요금이 발생하므로 연결 해제 및 Release까지 확인해야 종료됩니다.
>과제 목표 answer
1. 실습용 IAM 사용자 접근 및 리전 지정
루트 계정은 과도한 권한과 보안 위험이 있어 일상 작업에는 쓰지 않고, 최소 권한의 IAM 사용자(practice-user)로 분리합니다. 리전은 실제 AWS에서는 서울(ap-northeast-2)처럼 물리적 데이터센터 단위로 지정하며, sts get-caller-identity로 현재 주체(Account/ARN)를 확인합니다.

2. EC2 인스턴스 생성 및 키페어 원격 접속
인스턴스 생성 시 발급한 비대칭 키페어(.pem)로 본인 확인을 거치고, 개인키 권한을 chmod 400 practice-key.pem으로 잠근 뒤 ssh -i practice-key.pem ubuntu@<공인IP>로 접속합니다. 접속 후에는 hostname, whoami로 원격 호스트와 사용자 컨텍스트를 검증합니다.
OS(Ubuntu) 선택 이유: LTS 패키지 유지보수성과 실습 문서·명령어 호환성이 높기 때문입니다.
웹서버(Nginx) 선택 이유: 정적 응답 제공과 리버스 프록시 설정이 단순하고 메모리 오버헤드가 작기 때문입니다.

4. 인스턴스 내 웹 서버 구동 및 응답 확인
설명 포인트: 서버 내부에서 Nginx 같은 웹 서버를 기동한 뒤 curl -sI http://localhost로 HTTP/1.1 200 OK, Server, Content-Type 헤더를 확인해 리스닝 상태와 기본 응답 경로를 검증합니다.
로컬 대체 맥락: localhost:80이 닫혀 있을 때 Connection refused가 난 원인을 curl -v와 ss -tulpn으로 좁혔고, WSL2 내 서비스 기동 또는 포트 매핑 확인으로 연결 여부를 구분했습니다.
<img width="956" height="200" alt="image" src="https://github.com/user-attachments/assets/8937317a-5a40-4822-827d-a458d69a6e7e" />


6. AI API 호출 및 환경변수 기반 키 관리
설명 포인트: API 키를 코드나 저장소에 하드코딩하지 않고 AI_API_KEY(또는 GEMINI_API_KEY) 환경변수로 주입합니다. 검증 시에는 키 원문 대신 printenv | grep -c AI_API_KEY로 존재 여부만 확인하고, call_once.py로 단일 요청의 상태 코드(200)와 응답 본문을 기록합니다.
로컬 대체 맥락: AWS 자원 에뮬레이션과 별개로 실제 Gemini API 엔드포인트(gemini-3.5-flash-lite) 호출로 200 OK 응답을 확인했습니다.
<img width="622" height="63" alt="image" src="https://github.com/user-attachments/assets/9555f39d-dc48-4bf3-a4c2-a206944d5c30" />


8. 자원 추적·정리(잔여 확인) 및 과금 시점
설명 포인트: 생성한 인스턴스·볼륨·보안그룹을 목록으로 추적한 뒤 terminate-instances로 종료하고, shutting-down → terminated 전이, 볼륨 수 0, 기본 보안그룹(default)만 남았는지 재확인합니다.

9. 오류 메시지 기반 원인 좁히기 및 페어 기록
설명 포인트: 실패 지점의 원문 메시지(Connection refused, UnknownEndpoint, shutting-down 등)를 먼저 고정하고, 네트워크/포트/에뮬레이터 지원 범위 중 어디에 해당하는지 가설을 좁힌 뒤 실행한 조치와 결과를 한 쌍으로 기록합니다.
기록 템플릿:
오류: curl: (7) Failed to connect to localhost port 80 ... Connection refused
원인: WSL2 80번 포트 리스너 미실행
조치: ss -tulpn으로 포트 확인 후 Nginx 기동 또는 출력 재현으로 분리 기록






