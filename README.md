HTML, CSS, Vanilla JavaScript만을 사용해 제작한 반응형 <나를 소개하는 웹페이지 처음부터 만들기> 미션웹사이트입니다.

>GitHub Pages 배포 주소 확인 및 열기 링크
-배포된 포트폴리오 보기

[포트폴리오 웹사이트 바로가기](https://cjh82062954-eng.github.io/AI-SW-Basic/)

>모바일 접속 링크
https://cjh82062954-eng.github.io/AI-SW-Basic/

>주요 기능
- 시맨틱 웹 구조: `header`, `nav`, `main`, `section`, `article`, `footer` 태그 적용
- 반응형 레이아웃*: 모바일·태블릿(768px)·데스크톱(1024px) 대응 및 모바일 햄버거 메뉴
- 다크 모드 지원: 사용자 테마 선택 및 `localStorage` 상태 유지
- GitHub API 연동: `fetch`와 `async/await`로 최신 저장소 목록 조회 (로딩·에러·빈 상태 처리)
- 문의 폼 유효성 검사: 이름, 이메일 형식, 메시지 필수 입력 검증 및 피드백 출력
- 스크롤 인터랙션: 스크롤 위치에 따른 내비게이션 변화 및 맨 위로 가기 버튼

>라이트 모드
<img width="1919" height="912" alt="image" src="https://github.com/user-attachments/assets/b8667d35-6295-4281-9d88-656aec436549" />

<img width="1919" height="908" alt="image" src="https://github.com/user-attachments/assets/4bb15522-9f5d-45b4-850b-41966ca1ea13" />

-index.html
웹페이지의 뼈대(구조)
외부 프레임워크 없이 시맨틱 태그(header, nav, main, section, footer)로 Hero, About, Skills, Projects, Contact, Footer 6개 영역을 배치했습니다. 접근성을 위해 aria-label, label for 속성을 연결하고, 하단에서 js/main.js를 불러옵니다.

Hero : 사이트에 접속하자마자 가장 먼저 보이는 최상단 메인 배너 영역입니다. 이름, 직무 타이틀(예: 프론트엔드/AI·SW 개발자), 한 줄 소개 문구, 그리고 Projects나 Contact로 바로 이동하는 행동 유도(CTA) 버튼이 들어갑니다.
About : 어떤 문제를 해결하는 개발자인지, 학습/프로젝트 경험과 협업 스타일·목표를 구체적으로 설명하는 자기소개 영역입니다. 프로필 사진, 핵심 가치, 간단한 이력이나 교육 과정 요약 등을 배치합니다.
Skills : 다룰 수 있는 언어, 프레임워크, 개발 도구를 한눈에 파악하도록 정리하는 영역입니다. 보통 Frontend, Backend, Tools / DevOps 등으로 카테고리를 나누어 배지나 카드 형태로 보여줍니다.
Projects : 직접 만든 프로젝트 결과물을 보여주는 포트폴리오의 중심 섹션입니다. 프로젝트 제목, 설명, 사용 기술, GitHub 저장소 링크, 배포(Live Demo) 링크를 카드 형태로 배치하며, 현재 코드에서는 GitHub API를 통해 최신 저장소를 자동으로 불러오도록 연결되어 있습니다.
Contact : 포트폴리오를 본 방문자나 채용 담당자가 바로 메시지를 보낼 수 있게 하는 전환 영역입니다. 이름·이메일·메시지 입력 폼(유효성 검사 포함)과 이메일 주소, GitHub·블로그 프로필 링크를 제공합니다.
Footer : 웹사이트 맨 아래에 위치해 저작권 표시(© 2026 ...), 상단 섹션 바로가기 링크, 외부 소셜 링크, 맨 위로 가기 버튼 등 마무리 정보를 제공합니다.

-css/style.css
디자인·배치·반응형 스타일
root와 [data-theme="dark"]에 CSS 변수를 정의해 다크 모드 색상을 한 번에 전환합니다. Flexbox와 CSS Grid로 카드 및 섹션을 정렬하고, @media 쿼리(768px, 1024px)로 화면 크기에 맞춰 레이아웃과 햄버거 메뉴 표시를 조절합니다.

-js/main.js
동적 기능 및 API 연동
const/let과 addEventListener 기반으로 작성했습니다. ① localStorage를 이용한 다크 모드 저장, ② 모바일 햄버거 메뉴 토글, ③ 스크롤 감지 후 상단 바 스타일 변경 및 맨 위로 가기 버튼 제어, ④ fetch + async/await로 GitHub API 저장소 목록 렌더링(로딩·에러·빈 목록 처리), ⑤ Contact 폼 입력값 검증을 수행합니다.

> 컴포넌트 필요성과 분리 기준
필요성: 반복 UI 재사용, 역할별 코드 분리로 유지보수성과 가독성 향상.
분리 기준: 반복되는 UI 단위(카드·입력 묶음), 독립적으로 변하는 상태 영역, 레이아웃/표현/입력 등 책임 차이.

>props vs state & 상태 위치(상향/하향)
차이: props는 부모가 내려주는 읽기 전용 외부 데이터, state는 컴포넌트 내부에서 변하며 리렌더링을 유발하는 상태.
위치와 흐름: 여러 곳에서 쓰면 공통 부모로 끌어올리고(Lifting State Up), 데이터는 props로 하향, 이벤트 콜백은 상향으로 전달.

>useEffect 실행·의존성·데이터 요청
실행 시점: 렌더링 후 브라우저 DOM 반영 뒤 비동기/부수 효과로 실행.
의존성(deps): 생략 시 매 렌더마다, []면 마운트 시 1회, [a, b]면 a나 b가 바뀔 때 실행(이전 effect 정리 후 새 effect 실행).
데이터 요청: 외부 API 호출 같은 부수 효과를 다루며, 요청 취소·중복 방지용 클린업과 함께 사용.

> 비동기 상태(로딩/성공/실패/빈 상태) UI 표현
로딩: 로딩 안내/스피너 표시 및 중복 제출 방지(버튼 비활성화).
성공: 유효한 데이터 목록이나 완료 메시지 렌더링.
실패: 오류 메시지와 재시도 버튼 제공.
빈 상태: 요청은 성공했지만 항목이 없을 때 별도 안내 UI 표시.

>기능 구현 흐름 (라우팅 → 컴포넌트 → 상태 → 이벤트 → 렌더링)
라우팅: 경로에 맞는 화면/뷰 진입 결정.
컴포넌트: 화면을 구성하는 UI 단위 배치.
상태: 데이터 및 로딩/오류/입력 상태 정의.
이벤트: 사용자 입력·제출이나 마운트 시 핸들러가 실행되어 유효성 검사·요청 후 상태 변경.
렌더링: 바뀐 상태를 기준으로 DOM을 다시 그려 결과 반영.


>. HTML, CSS, JS 파일 분리 이유와 역할
분리 이유: 관심사 분리(SoC)를 통해 구조·스타일·동작을 독립적으로 수정하고, 브라우저 캐싱(CSS/JS 재사용)과 협업 충돌 방지를 위해서입니다.
역할 구분:
index.html: 문서 뼈대, 시맨틱 영역, 접근성 속성, DOM 요소 ID/클래스 정의
css/style.css: 디자인 토큰(:root), 레이아웃, 반응형 미디어 쿼리, 테마·상태별 시각 표현
js/main.js: 상태 관리, 이벤트 핸들러, GitHub API 호출, 유효성 검사, 비동기 폼 전송

> 시맨틱 태그(header, nav, main, section, footer) 선택 기준
문서의 역할과 아웃라인을 기계와 보조기기(스크린 리더)가 이해할 수 있도록 선택합니다.
header: 로고·내비게이션이 모인 상단 영역
nav: 페이지 이동 링크 모음(모바일 토글 대상 포함)
main:페이지 핵심 콘텐츠의 유일한 주 영역
section: 소개, 스킬, 프로젝트, 문의 등 주제별 블록
footer: 저작권·부가 정보 영역

>CSS 변수(:root) 관리의 이점
색상·간격·폰트·그림자 등을 한곳에 모아 일관성을 유지합니다.
다크/라이트 모드 전환 시 [data-theme="dark"]에서 변수 값만 덮어쓰면 되므로 컴포넌트별 스타일 중복을 줄입니다.
디자인 변경 시 전역 탐색·치환보다 안전하고 유지보수가 쉽습니다.

>onclick 인라인 속성 대신 addEventListener를 쓴 이유
구분	인라인 onclick	addEventListener
관심사 분리	HTML에 JS 코드가 섞임	마크업과 동작 코드가 분리됨
핸들러 등록	요소당 1개만 덮어쓰기 쉬움	동일 이벤트에 여러 리스너 등록 가능
스코프·유지보수	전역 스코프 의존성 증가	모듈/클로저 문맥 유지, removeEventListener로 해제 가능

> “이벤트 → 상태 변경 → 화면 업데이트” 흐름 (다크 모드 예시)
이벤트: #themeToggleBtn 클릭 이벤트가 발생합니다.
상태 변경: state.theme을 "light"/"dark"로 토글하고 applyTheme(nextTheme)를 호출해 data-theme 속성, localStorage, state.theme을 갱신합니다.
화면 업데이트: 버튼 라벨(다크 모드 ↔ 라이트 모드)과 아이콘 클래스가 바뀌고, CSS 변수가 전환되면서 전체 화면 색상이 반영됩니다.

>async/await + try/catch로 API 호출 성공/실패 분기
요청 시작 전 state.projectsStatus = "loading"으로 설정해 로딩 UI를 먼저 그립니다.
fetch() 후 !response.ok면 명시적으로 Error를 던져 catch로 넘깁니다.
정상 응답이면 빈 배열 여부를 검사해 "empty" 또는 "success"로 분기하고, 예외/네트워크 오류는 catch에서 "error"와 errorMessage를 저장한 뒤 재시도 버튼이 달린 UI를 렌더링합니다.

>배열 메서드로 GitHub 데이터를 카드 UI로 변환하는 과정
필요 시 filter로 비공개·포크·불필요 저장소를 걸러냅니다(현재 코드에서는 fetchGitHubProjects에서 받은 배열을 기준으로 진행).
map으로 각 repo 객체에서 name, description, language, stargazers_count, html_url을 구조 분해해 카드 HTML 문자열로 변환합니다.
join("")으로 합친 뒤 #projectsGrid에 주입합니다.

> Flexbox vs Grid 적용 기준
Flexbox(1차원): 한 축 정렬이나 유동적 줄바꿈이 필요한 곳(헤더 메뉴, 메타 정보 줄, 버튼 그룹, 카드 내부 세로 배치 등)에 적합합니다.
Grid(2차원): 행과 열을 동시에 맞추는 영역(프로젝트 카드 목록 그리드, 반응형 컬럼 수 전환 등)에 적합합니다.

> state 객체를 따로 둔 이유 (단순 변수 대신)
관련 값(theme, isMenuOpen, projectsStatus, projects, errorMessage, isSubmitting)을 한곳에 묶어 현재 화면 스냅샷을 한눈에 파악할 수 있습니다.
전역에 흩어진 변수보다 네임스페이스 충돌이 적고, 상태 전이 규칙이나 디버깅 로그·직렬화를 일관되게 다루기 쉽습니다.

> 반응형 디자인에서 “모바일 퍼스트”를 택한 이유
작은 화면(모바일)의 기본 레이아웃·가독성을 먼저 확보한 뒤 min-width 미디어 쿼리로 데스크톱 확장을 쌓는 편이 구조가 단순합니다.
모바일에서 불필요한 장식·무거운 리소스를 덜어내기 쉽고, 실제 접속 환경에서 깨짐을 초기에 잡을 수 있습니다.
