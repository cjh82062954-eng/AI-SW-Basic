>기능 요구 사항
- [ ] IAM 최소 권한 정책(`iam-least-privilege-policy.json`) 정의
- [ ] Nginx 설치 및 웹 서비스 설정 스크립트(`setup-nginx.sh`) 구성
- [ ] 배포/동작 상태를 점검하는 검증 스크립트(`verify.sh`) 실행

>구성 파일
- `iam-least-privilege-policy.json`: 최소 권한 IAM 정책
- `setup-nginx.sh`: Nginx 설정 및 시작 스크립트
- `verify.sh`: 서비스 및 응답 검증 스크립트

구글 클라우드를 통해 실습

>아키텍처 다이어그램(ASCII 스케치)
<img width="680" height="313" alt="image" src="https://github.com/user-attachments/assets/daff7877-448c-437a-934c-938e2f9ba36c" />

>외부 접속 예시 (A/B 택 1) (A) 브라우저 주소창 (http://x.x.x.x) 화면 출력(예시) Welcome to nginx! 또는 Hello Cloud (B) 헬스체크 호출 (GET http://x.x.x.x/health) 응답(예시) 200 OK OK
-B를 선택
<img width="1046" height="193" alt="image" src="https://github.com/user-attachments/assets/d924e427-8117-40da-9393-3f5b1c9cd2b7" />

>트러블슈팅 보고서 템플릿 
외부 /health 호출 타임아웃 (curl: (28) Failed to connect)
증상: WSL2 Ubuntu에서 curl -i http://35.216.75.216/health 실행 시 80번 포트 연결 실패(타임아웃).
외부 /health 호출 타임아웃 (curl: (28) Failed to connect)
증상: WSL2 Ubuntu에서 curl -i http://35.216.75.216/health 실행 시 80번 포트 연결 실패(타임아웃).
원인 확인: VM 내부 SSH에서 systemctl status nginx 및 curl -i http://127.0.0.1/health가 200 OK를 반환하므로 앱/Nginx는 정상이고, GCP VPC 방화벽 인바운드 TCP 80 규칙이 미적용 상태였음.
조치: VPC 네트워크 방화벽에서 allow-http-80 규칙(인그레스, 허용, 소스 0.0.0.0/0, tcp:80) 생성 후 재검증.
결과: curl -i --max-time 5 http://35.216.75.216/health에서 HTTP/1.1 200 OK 및 OK 확인.
<img width="1049" height="193" alt="image" src="https://github.com/user-attachments/assets/46a49c30-fc34-45d4-beb5-181250311b52" />

>리소스 정리 체크리스트
-EC2 인스턴스 Terminated 확인
<img width="1005" height="76" alt="image" src="https://github.com/user-attachments/assets/37a066c0-5016-45a3-bf88-b8e60a0120ad" />

-EBS 볼륨(미사용 포함) 삭제 확인
<img width="1009" height="296" alt="image" src="https://github.com/user-attachments/assets/0355da56-3ec3-4bd0-8e95-1ced312b2030" />

-Elastic IP Release 확인(할당했다면)
<img width="1000" height="160" alt="image" src="https://github.com/user-attachments/assets/8a5867d0-fd18-47cb-bccd-05e3292c0dd3" />

-Internet Gateway Detach 및 삭제 확인
<img width="1014" height="390" alt="image" src="https://github.com/user-attachments/assets/3e065626-23f2-4c57-bb9e-18d8125e7b19" />

-VPC 및 Subnet/Route Table 삭제 확인
VPC
<img width="938" height="61" alt="image" src="https://github.com/user-attachments/assets/936b17f0-75e2-4e57-89eb-41c8028097dd" />
서브넷
edern@DESKTOP-V60E01R:/mnt/c/Users/user/Desktop/Basic$ gcloud compute networks subnets list --filter="network:default"
NAME     REGION                   NETWORK  RANGE          STACK_TYPE  IPV6_ACCESS_TYPE  INTERNAL_IPV6_PREFIX  EXTERNAL_IPV6_PREFIX  UTILIZATION_DETAILS
default  us-central1              default  10.128.0.0/20  IPV4_ONLY
default  europe-west1             default  10.132.0.0/20  IPV4_ONLY
default  us-west1                 default  10.138.0.0/20  IPV4_ONLY
default  asia-east1               default  10.140.0.0/20  IPV4_ONLY
default  us-east1                 default  10.142.0.0/20  IPV4_ONLY
default  asia-northeast1          default  10.146.0.0/20  IPV4_ONLY
default  asia-southeast1          default  10.148.0.0/20  IPV4_ONLY
default  us-east4                 default  10.150.0.0/20  IPV4_ONLY
default  australia-southeast1     default  10.152.0.0/20  IPV4_ONLY
default  europe-west2             default  10.154.0.0/20  IPV4_ONLY
default  europe-west3             default  10.156.0.0/20  IPV4_ONLY
default  southamerica-east1       default  10.158.0.0/20  IPV4_ONLY
default  asia-south1              default  10.160.0.0/20  IPV4_ONLY
default  northamerica-northeast1  default  10.162.0.0/20  IPV4_ONLY
default  europe-west4             default  10.164.0.0/20  IPV4_ONLY
default  europe-north1            default  10.166.0.0/20  IPV4_ONLY
default  us-west2                 default  10.168.0.0/20  IPV4_ONLY
default  asia-east2               default  10.170.0.0/20  IPV4_ONLY
default  europe-west6             default  10.172.0.0/20  IPV4_ONLY
default  asia-northeast2          default  10.174.0.0/20  IPV4_ONLY
default  asia-northeast3          default  10.178.0.0/20  IPV4_ONLY
default  us-west3                 default  10.180.0.0/20  IPV4_ONLY
default  us-west4                 default  10.182.0.0/20  IPV4_ONLY
default  asia-southeast2          default  10.184.0.0/20  IPV4_ONLY
default  europe-central2          default  10.186.0.0/20  IPV4_ONLY
default  northamerica-northeast2  default  10.188.0.0/20  IPV4_ONLY
default  asia-south2              default  10.190.0.0/20  IPV4_ONLY
default  australia-southeast2     default  10.192.0.0/20  IPV4_ONLY
default  southamerica-west1       default  10.194.0.0/20  IPV4_ONLY
default  europe-west8             default  10.198.0.0/20  IPV4_ONLY
default  europe-west9             default  10.200.0.0/20  IPV4_ONLY
default  us-east5                 default  10.202.0.0/20  IPV4_ONLY
default  europe-southwest1        default  10.204.0.0/20  IPV4_ONLY
default  us-south1                default  10.206.0.0/20  IPV4_ONLY
default  me-west1                 default  10.208.0.0/20  IPV4_ONLY
default  europe-west12            default  10.210.0.0/20  IPV4_ONLY
default  me-central1              default  10.212.0.0/20  IPV4_ONLY
default  europe-west10            default  10.214.0.0/20  IPV4_ONLY
default  africa-south1            default  10.218.0.0/20  IPV4_ONLY
default  northamerica-south1      default  10.224.0.0/20  IPV4_ONLY
default  europe-north2            default  10.226.0.0/20  IPV4_ONLY
default  asia-southeast3          default  10.232.0.0/20  IPV4_ONLY
라우팅 테이블
edern@DESKTOP-V60E01R:/mnt/c/Users/user/Desktop/Basic$ gcloud compute routes list --filter="network:default AND priority<1000"
NAME                              NETWORK  DEST_RANGE     NEXT_HOP  PRIORITY
default-route-r-02279fda087385ea  default  10.208.0.0/20  default   0
default-route-r-03a57ee68c88080b  default  10.212.0.0/20  default   0
default-route-r-0742906272c37428  default  10.128.0.0/20  default   0
default-route-r-0e7ffd3ae2262c6c  default  10.202.0.0/20  default   0
default-route-r-1398a0c8927c38d5  default  10.158.0.0/20  default   0
default-route-r-17d44a143f296077  default  10.198.0.0/20  default   0
default-route-r-192ac3be505b4f4e  default  10.148.0.0/20  default   0
default-route-r-264e1c9573f0f242  default  10.192.0.0/20  default   0
default-route-r-2a6559d24277f9d1  default  10.226.0.0/20  default   0
default-route-r-2d7ed4d46f9cf838  default  10.200.0.0/20  default   0
default-route-r-2f7f75ddd814ea21  default  10.214.0.0/20  default   0
default-route-r-3cf0fd73a0ac1abe  default  10.140.0.0/20  default   0
default-route-r-45b07362d0d8b9a6  default  10.152.0.0/20  default   0
default-route-r-4a836e74e8b674d5  default  10.182.0.0/20  default   0
default-route-r-4c6c80a36526ca1e  default  10.162.0.0/20  default   0
default-route-r-513381a9f1a92eed  default  10.184.0.0/20  default   0
default-route-r-5b36582f35901185  default  10.218.0.0/20  default   0
default-route-r-6cf0388656e61466  default  10.160.0.0/20  default   0
default-route-r-7cded90f0e7a0bc1  default  10.172.0.0/20  default   0
default-route-r-a0ebf28a3e37205b  default  10.156.0.0/20  default   0
default-route-r-a4b5a3073777e6f0  default  10.154.0.0/20  default   0
default-route-r-a5d92cc1b4257c0d  default  10.132.0.0/20  default   0
default-route-r-aa551b9ec80b1487  default  10.174.0.0/20  default   0
default-route-r-b1fb0739ed502287  default  10.190.0.0/20  default   0
default-route-r-b5b29544583388b9  default  10.194.0.0/20  default   0
default-route-r-b62cb08eb38ac14b  default  10.210.0.0/20  default   0
default-route-r-bca1cb723bbc2532  default  10.180.0.0/20  default   0
default-route-r-c5d3dcdd1ec7a842  default  10.188.0.0/20  default   0
default-route-r-c628dd58a48a015c  default  10.142.0.0/20  default   0
default-route-r-c6b963f2bfae9c77  default  10.168.0.0/20  default   0
default-route-r-c776a3c3acf6e12e  default  10.164.0.0/20  default   0
default-route-r-c91fdb80774a14e2  default  10.146.0.0/20  default   0
default-route-r-cbe56ee14e107c58  default  10.224.0.0/20  default   0
default-route-r-cc247392b838e7d3  default  10.204.0.0/20  default   0
default-route-r-cd122eba3801dc23  default  10.166.0.0/20  default   0
default-route-r-d188a85caea3916f  default  10.186.0.0/20  default   0
default-route-r-d6ff0dadbd22efab  default  10.170.0.0/20  default   0
default-route-r-d729904afde030ee  default  10.206.0.0/20  default   0
default-route-r-d8f02dfc50e49411  default  10.178.0.0/20  default   0
default-route-r-e5dc3c0cd5bde911  default  10.150.0.0/20  default   0
default-route-r-eb54c271197e451d  default  10.138.0.0/20  default   0
default-route-r-ebd0b9fff1dd22ff  default  10.232.0.0/20  default   0

-NAT Gateway 삭제 확인
<img width="1014" height="76" alt="image" src="https://github.com/user-attachments/assets/5ade4659-7310-4fa6-85ac-4a9b9b14c5d9" />

-ELB/ALB 삭제 확인
<img width="939" height="80" alt="image" src="https://github.com/user-attachments/assets/48c020b4-31ab-426f-b2ef-d97b9764f134" />

-RDS 삭제 확인
<img width="1003" height="154" alt="image" src="https://github.com/user-attachments/assets/837addb3-8473-4979-8165-14ed7c3e9cec" />

-모든 리소스 삭제 후 Billing Dashboard에서 과금 항목이 남지 않는지 확인
<img width="1329" height="562" alt="image" src="https://github.com/user-attachments/assets/ab6f95a4-8a7a-4edf-94f6-ee2f8aa66cae" />

1. VPC, Subnet, Route Table, Internet Gateway 역할과 트래픽 흐름
VPC (Virtual Private Cloud): 클라우드 안에 만든 나만의 격리된 가상 네트워크 경계입니다. IP 대역(CIDR)을 정의하고 내부 리소스가 놓일 공간을 제공합니다.
Subnet (서브넷): VPC의 IP 대역을 용도별로 쪼갠 구역입니다. 보통 외부 노출이 필요한 퍼블릭 서브넷과 DB·내부 서버용 프라이빗 서브넷으로 나눕니다.
Route Table (라우팅 테이블): 목적지 IP 대역에 따라 패킷을 어디로 보낼지 결정하는 이정표입니다. 서브넷과 연결되어 내부 통신인지 외부 게이트웨이로 나갈지 정합니다.
Internet Gateway (IGW): VPC와 인터넷 사이의 출입구입니다. 퍼블릭 IP가 있는 리소스가 외부와 통신할 수 있게 해줍니다.
트래픽 흐름(외부 → 내부):
인터넷에서 출발한 요청이 IGW를 통해 VPC로 들어오고, 해당 서브넷에 연결된 Route Table 규칙에 따라 대상 Subnet의 인스턴스로 전달됩니다. 응답은 역순으로 인스턴스 → Route Table → IGW → 외부로 나갑니다.

2. Security Group과 IAM의 역할 차이 및 최소 권한 원칙
Security Group (보안 그룹): 네트워크/패킷 레벨의 가상 방화벽입니다. 인스턴스나 ENI 단위에 붙어 출발지/대상 IP, 포트, 프로토콜 기준으로 트래픽을 제어합니다. 상태 저장(Stateful) 방식이라 인바운드가 허용되면 그에 대한 아웃바운드 응답은 자동으로 허용됩니다.
IAM (Identity and Access Management): 신원/API 레벨의 접근 제어입니다. 사용자·역할·서비스가 어떤 AWS API를 어떤 리소스에 호출할 수 있는지(예: s3:GetObject, ec2:DescribeInstances) 결정합니다.
최소 권한 원칙 (Least Privilege):
왜 적용하나: 계정 탈취, 키 노출, 스크립트 실수 시 피해 범위를 최소화하기 위해서입니다.
어떻게 적용하나: 와일드카드(*) 대신 필요한 서비스·액션·리소스 ARN만 지정하고, 사람에게는 장기 키보다 임시 세션/역할을 부여하며, 주기적으로 미사용 권한을 회수합니다.

3. 외부 요청이 EC2 웹 서버까지 도달하기 위한 필수 설정
라우팅: 서브넷의 Route Table에 0.0.0.0/0 → igw-xxxx 경로가 있어야 외부 요청을 받고 응답을 돌려보낼 수 있습니다.
퍼블릭 IP (또는 NAT/로드밸런서 구조): EC2가 인터넷에서 직접 접근되려면 퍼블릭 IP(또는 탄력적 IP)가 할당되어야 하며, IGW가 VPC에 연결(Attach)되어 있어야 합니다.
보안 그룹 & OS/앱 상태:
인바운드 규칙에 웹 포트(예: 80/TCP 또는 443/TCP)가 열려 있어야 합니다.
EC2 내부에서 웹 서버 프로세스가 바인딩되어 실행 중이어야 하고, NACL을 쓰는 경우 양방향(요청·임시 포트 응답)이 막혀 있지 않아야 합니다.

4. 로그·증상 기반 트러블슈팅 절차 (가설 → 검증 → 조치)
증상·로그 수집: 타임아웃인지 4xx/5xx인지, 권한 거부(AccessDenied)인지 구분하고 웹 서버 로그, 시스템 로그, 콘솔 이벤트/메트릭을 확보합니다.
가설 수립: 계층별로 원인을 좁힙니다(예: DNS/IP 실패 → 라우팅/IGW 누락 → 보안 그룹 차단 → 앱 미기동).
단일 변수 검증: 한 번에 하나씩 확인합니다(예: 로컬 curl로 앱 기동 확인 → 보안 그룹 포트 점검 → Route Table 확인).
조치 및 재검증: 원인 설정을 수정한 뒤 동일 요청으로 재현 여부를 확인하고, 변경 내역과 재발 방지 기준을 남깁니다.

5. 클라우드 과금 요인과 안전한 리소스 정리 순서
대표 과금 요인:
컴퓨팅: 실행 중/중지 상태 일부(EBS 연결 유지 등)의 EC2, RDS 인스턴스
스토리지/백업: 미사용 EBS 볼륨, 스냅샷, AMI
네트워크: 할당만 해둔 미사용 Elastic IP, NAT Gateway 시간/데이터 처리량, 데이터 송신(Egress) 트래픽, 로드 밸런서
안전한 정리 순서와 이유:
EC2 인스턴스 종료(Terminate) → 실행 중 과금을 멈추고 볼륨/ENI 점유를 해제합니다.
ELB/ALB, RDS 삭제 → 상위 서비스와 연결된 네트워크 인터페이스·스토리지 종속성을 끊습니다.
NAT Gateway 삭제 및 Elastic IP Release → 시간당 비용이 큰 네트워크 자원을 회수합니다.
EBS 볼륨(미사용 포함) 삭제 → 분리된 디스크 잔존 과금을 막습니다.
Internet Gateway Detach & 삭제 → VPC에 붙어 있으면 VPC 삭제가 실패하므로 먼저 뗍니다.
Subnet / Route Table 삭제 후 VPC 삭제 → 하위 네트워크 리소스를 비워야 VPC가 삭제됩니다.
Billing 확인(실제 계정 기준) → 누락된 리전이나 잔여 과금 항목이 없는지 최종 점검합니다.















