HTML, CSS, Vanilla JavaScript만을 사용해 제작한 반응형 <나를 소개하는 웹페이지 처음부터 만들기> 미션웹사이트입니다.

>주요 기능
- 시맨틱 웹 구조: `header`, `nav`, `main`, `section`, `article`, `footer` 태그 적용
- 반응형 레이아웃*: 모바일·태블릿(768px)·데스크톱(1024px) 대응 및 모바일 햄버거 메뉴
- 다크 모드 지원: 사용자 테마 선택 및 `localStorage` 상태 유지
- GitHub API 연동: `fetch`와 `async/await`로 최신 저장소 목록 조회 (로딩·에러·빈 상태 처리)
- 문의 폼 유효성 검사: 이름, 이메일 형식, 메시지 필수 입력 검증 및 피드백 출력
- 스크롤 인터랙션: 스크롤 위치에 따른 내비게이션 변화 및 맨 위로 가기 버튼

>라이트 모드
<img width="1919" height="912" alt="image" src="https://github.com/user-attachments/assets/b8667d35-6295-4281-9d88-656aec436549" />
<img width="1919" height="909" alt="image" src="https://github.com/user-attachments/assets/fc41efbd-098e-45b6-8075-f187a8691ccc" />
<img width="1912" height="911" alt="image" src="https://github.com/user-attachments/assets/8dae7191-874c-4baa-99ea-33430b596f7d" />

>다크 모드
<img width="1919" height="908" alt="image" src="https://github.com/user-attachments/assets/4bb15522-9f5d-45b4-850b-41966ca1ea13" />
<img width="1919" height="914" alt="image" src="https://github.com/user-attachments/assets/033cebf2-3e73-49ff-97d0-97874ae99b94" />
<img width="1919" height="908" alt="image" src="https://github.com/user-attachments/assets/384fdf59-ac4b-424c-b28d-2b996d3d4689" />

-index.html
웹페이지의 뼈대(구조)
외부 프레임워크 없이 시맨틱 태그(header, nav, main, section, footer)로 Hero, About, Skills, Projects, Contact, Footer 6개 영역을 배치했습니다. 접근성을 위해 aria-label, label for 속성을 연결하고, 하단에서 js/main.js를 불러옵니다.

-css/style.css
디자인·배치·반응형 스타일
root와 [data-theme="dark"]에 CSS 변수를 정의해 다크 모드 색상을 한 번에 전환합니다. Flexbox와 CSS Grid로 카드 및 섹션을 정렬하고, @media 쿼리(768px, 1024px)로 화면 크기에 맞춰 레이아웃과 햄버거 메뉴 표시를 조절합니다.

-js/main.js
동적 기능 및 API 연동
const/let과 addEventListener 기반으로 작성했습니다. ① localStorage를 이용한 다크 모드 저장, ② 모바일 햄버거 메뉴 토글, ③ 스크롤 감지 후 상단 바 스타일 변경 및 맨 위로 가기 버튼 제어, ④ fetch + async/await로 GitHub API 저장소 목록 렌더링(로딩·에러·빈 목록 처리), ⑤ Contact 폼 입력값 검증을 수행합니다.
