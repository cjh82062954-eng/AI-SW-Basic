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

>아키텍처 다이어그램(ASCII 스케치)
<img width="525" height="322" alt="image" src="https://github.com/user-attachments/assets/863a8793-8f5d-493b-8d16-dc86d64ba238" />

>외부 접속 예시 (A/B 택 1) (A) 브라우저 주소창 (http://x.x.x.x) 화면 출력(예시) Welcome to nginx! 또는 Hello Cloud (B) 헬스체크 호출 (GET http://x.x.x.x/health) 응답(예시) 200 OK OK
-B를 선택
<img width="941" height="202" alt="image" src="https://github.com/user-attachments/assets/6a9c80d1-ee1b-40f3-80f0-36c0bde2b51f" />

>트러블슈팅 보고서 템플릿 
1. 증상 (Symptom)
- `bash verify.sh 3.35.x.x` 실행 시 아래와 같은 오류 발생
  curl: (6) Could not resolve host: 3.35.x.x
2. 원인 (Root Cause)
- 실제 EC2 퍼블릭 IPv4 주소 대신 문서의 예시용 자리표시자(`3.35.x.x`)를 그대로 인자로 전달하여 DNS 조회가 실패함.
3. 조치 (Action Taken)
- AWS EC2 콘솔(인스턴스 목록)에서 실제 실행 중인(`running`) 인스턴스의 퍼블릭 IPv4 주소를 확인.
- 실제 IP로 `bash verify.sh <실제_퍼블릭IP>`를 재실행하여 HTTP 응답(`200 OK`) 여부 검증.
4. 재발 방지 (Prevention)
- `verify.sh` 상단에 IPv4 형식 검증 로직을 추가해 자리표시자(`x.x.x.x`)나 빈 값 입력 시 즉시 안내 메시지를 출력하고 종료하도록 개선.

>리소스 정리 체크리스트
-EC2 인스턴스 Terminated 확인
<img width="1087" height="98" alt="image" src="https://github.com/user-attachments/assets/f4ec4bea-aa26-434a-8a44-50583c68a178" />

-EBS 볼륨(미사용 포함) 삭제 확인
<img width="1092" height="101" alt="image" src="https://github.com/user-attachments/assets/83504d55-788e-4011-8b75-65b612677480" />

-Elastic IP Release 확인(할당했다면)
<img width="1008" height="85" alt="image" src="https://github.com/user-attachments/assets/b46c38e8-c8e1-4f88-a0ec-c475f59b77ec" />

-Internet Gateway Detach 및 삭제 확인
<img width="1066" height="119" alt="image" src="https://github.com/user-attachments/assets/ad767971-f1f5-4422-b45e-93c607ad0738" />

-VPC 및 Subnet/Route Table 삭제 확인
VPC
<img width="942" height="440" alt="image" src="https://github.com/user-attachments/assets/0f1b0c33-afe8-4298-b17e-72e28e08953d" />
서브넷
edern@DESKTOP-V60E01R:/mnt/c/Users/user/Desktop/Basic$ aws ec2 describe-subnets --output table
--------------------------------------------------------------------------------------------------------------
|                                               DescribeSubnets                                              |
+------------------------------------------------------------------------------------------------------------+
||                                                  Subnets                                                 ||
|+------------------------------+---------------------------------------------------------------------------+|
||  AssignIpv6AddressOnCreation |  False                                                                    ||
||  AvailabilityZone            |  ap-northeast-2a                                                          ||
||  AvailabilityZoneId          |  apne2-az1                                                                ||
||  AvailableIpAddressCount     |  4091                                                                     ||
||  CidrBlock                   |  172.31.0.0/20                                                            ||
||  DefaultForAz                |  True                                                                     ||
||  EnableDns64                 |  False                                                                    ||
||  Ipv6Native                  |  False                                                                    ||
||  MapPublicIpOnLaunch         |  True                                                                     ||
||  OwnerId                     |  000000000000                                                             ||
||  State                       |  available                                                                ||
||  SubnetArn                   |  arn:aws:ec2:ap-northeast-2:000000000000:subnet/subnet-a4d9a8f04e948fa95  ||
||  SubnetId                    |  subnet-a4d9a8f04e948fa95                                                 ||
||  VpcId                       |  vpc-62237beaa3a956134                                                    ||
|+------------------------------+---------------------------------------------------------------------------+|
|||                                      PrivateDnsNameOptionsOnLaunch                                     |||
||+-------------------------------------------------------------------------------+------------------------+||
|||  EnableResourceNameDnsAAAARecord                                              |  False                 |||
|||  EnableResourceNameDnsARecord                                                 |  False                 |||
|||  HostnameType                                                                 |  ip-name               |||
||+-------------------------------------------------------------------------------+------------------------+||
||                                                  Subnets                                                 ||
|+------------------------------+---------------------------------------------------------------------------+|
||  AssignIpv6AddressOnCreation |  False                                                                    ||
||  AvailabilityZone            |  ap-northeast-2b                                                          ||
||  AvailabilityZoneId          |  apne2-az2                                                                ||
||  AvailableIpAddressCount     |  4091                                                                     ||
||  CidrBlock                   |  172.31.16.0/20                                                           ||
||  DefaultForAz                |  True                                                                     ||
||  EnableDns64                 |  False                                                                    ||
||  Ipv6Native                  |  False                                                                    ||
||  MapPublicIpOnLaunch         |  True                                                                     ||
||  OwnerId                     |  000000000000                                                             ||
||  State                       |  available                                                                ||
||  SubnetArn                   |  arn:aws:ec2:ap-northeast-2:000000000000:subnet/subnet-08f7e876fee52dede  ||
||  SubnetId                    |  subnet-08f7e876fee52dede                                                 ||
||  VpcId                       |  vpc-62237beaa3a956134                                                    ||
|+------------------------------+---------------------------------------------------------------------------+|
|||                                      PrivateDnsNameOptionsOnLaunch                                     |||
||+-------------------------------------------------------------------------------+------------------------+||
|||  EnableResourceNameDnsAAAARecord                                              |  False                 |||
|||  EnableResourceNameDnsARecord                                                 |  False                 |||
|||  HostnameType                                                                 |  ip-name               |||
||+-------------------------------------------------------------------------------+------------------------+||
||                                                  Subnets                                                 ||
|+------------------------------+---------------------------------------------------------------------------+|
||  AssignIpv6AddressOnCreation |  False                                                                    ||
||  AvailabilityZone            |  ap-northeast-2c                                                          ||
||  AvailabilityZoneId          |  apne2-az3                                                                ||
||  AvailableIpAddressCount     |  4091                                                                     ||
||  CidrBlock                   |  172.31.32.0/20                                                           ||
||  DefaultForAz                |  True                                                                     ||
||  EnableDns64                 |  False                                                                    ||
||  Ipv6Native                  |  False                                                                    ||
||  MapPublicIpOnLaunch         |  True                                                                     ||
||  OwnerId                     |  000000000000                                                             ||
||  State                       |  available                                                                ||
||  SubnetArn                   |  arn:aws:ec2:ap-northeast-2:000000000000:subnet/subnet-d350241bd0a3604ad  ||
||  SubnetId                    |  subnet-d350241bd0a3604ad                                                 ||
||  VpcId                       |  vpc-62237beaa3a956134                                                    ||
|+------------------------------+---------------------------------------------------------------------------+|
|||                                      PrivateDnsNameOptionsOnLaunch                                     |||
||+-------------------------------------------------------------------------------+------------------------+||
|||  EnableResourceNameDnsAAAARecord                                              |  False                 |||
|||  EnableResourceNameDnsARecord                                                 |  False                 |||
|||  HostnameType                                                                 |  ip-name               |||
||+-------------------------------------------------------------------------------+------------------------+||
||                                                  Subnets                                                 ||
|+------------------------------+---------------------------------------------------------------------------+|
||  AssignIpv6AddressOnCreation |  False                                                                    ||
||  AvailabilityZone            |  ap-northeast-2d                                                          ||
||  AvailabilityZoneId          |  apne2-az4                                                                ||
||  AvailableIpAddressCount     |  4091                                                                     ||
||  CidrBlock                   |  172.31.48.0/20                                                           ||
||  DefaultForAz                |  True                                                                     ||
||  EnableDns64                 |  False                                                                    ||
||  Ipv6Native                  |  False                                                                    ||
||  MapPublicIpOnLaunch         |  True                                                                     ||
||  OwnerId                     |  000000000000                                                             ||
||  State                       |  available                                                                ||
||  SubnetArn                   |  arn:aws:ec2:ap-northeast-2:000000000000:subnet/subnet-38add2189170f69a6  ||
||  SubnetId                    |  subnet-38add2189170f69a6                                                 ||
||  VpcId                       |  vpc-62237beaa3a956134                                                    ||
|+------------------------------+---------------------------------------------------------------------------+|
|||                                      PrivateDnsNameOptionsOnLaunch                                     |||
||+-------------------------------------------------------------------------------+------------------------+||
|||  EnableResourceNameDnsAAAARecord                                              |  False                 |||
|||  EnableResourceNameDnsARecord                                                 |  False                 |||
|||  HostnameType                                                                 |  ip-name               |||
||+-------------------------------------------------------------------------------+------------------------+||
라우팅 테이블
<img width="1008" height="495" alt="image" src="https://github.com/user-attachments/assets/dd80545f-b0fa-48e2-bbb5-40b0ba35094e" />

-NAT Gateway 삭제 확인
<img width="1036" height="82" alt="image" src="https://github.com/user-attachments/assets/991ba7c7-ad3c-41d2-8a0f-beb6bf77ac5a" />

-ELB/ALB 삭제 확인
빈 테이블(또는 미지원 안내 후 통과)이면 ALB/NLB 없음
<img width="1088" height="45" alt="image" src="https://github.com/user-attachments/assets/7b2eb742-30d0-45ab-9d9e-3ae73333b564" />

-RDS 삭제 확인
빈 테이블(또는 미지원 안내 후 통과)이면 DB 인스턴스 없음
<img width="1088" height="42" alt="image" src="https://github.com/user-attachments/assets/b96e212c-deea-4f0d-ba9d-61102a2d1b5e" />

-iam-least-privilege.json는 관리자 권한(AdministratorAccess) 대신 ap-northeast-2 리전 내 VPC·Subnet·IGW·SG·EC2 조회 및 생성·삭제 작업에 필요한 범위만 허용하도록 설계한 IAM 최소권한 정책 문서입니다.
-nginx-health는 EC2 위 Nginx 웹 서버가 /health 경로 요청에 대해 200 OK와 OK 문자열을 고정 반환하도록 라우팅을 정의하는 설정 파일입니다.
-verify_ec2.sh는 제출 캡처 전에 루트 페이지와 /health 엔드포인트의 HTTP 상태 코드 및 응답 본문을 자동으로 점검해 정상 동작을 빠르게 확인하는 검증 스크립트입니다.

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















