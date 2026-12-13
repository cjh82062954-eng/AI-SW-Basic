cd /mnt/c/Users/USER/Desktop/Basic

cat << 'EOF' > README.md
# 개인 포트폴리오 웹사이트 (AI-SW-Basic)

HTML, CSS, Vanilla JavaScript만을 사용해 제작한 반응형 개인 포트폴리오 웹사이트입니다.

## 주요 기능
- **시맨틱 웹 구조**: `header`, `nav`, `main`, `section`, `article`, `footer` 태그 적용
- **반응형 레이아웃**: 모바일·태블릿(768px)·데스크톱(1024px) 대응 및 모바일 햄버거 메뉴
- **다크 모드 지원**: 사용자 테마 선택 및 `localStorage` 상태 유지
- **GitHub API 연동**: `fetch`와 `async/await`로 최신 저장소 목록 조회 (로딩·에러·빈 상태 처리)
- **문의 폼 유효성 검사**: 이름, 이메일 형식, 메시지 필수 입력 검증 및 피드백 출력
- **스크롤 인터랙션**: 스크롤 위치에 따른 내비게이션 변화 및 맨 위로 가기 버튼

## 폴더 구조
```text
Basic/
├── index.html       # 전체 페이지 구조 및 시맨틱 마크업
├── css/
│   └── style.css    # CSS 변수, 다크 모드 테마, Flexbox/Grid 반응형 스타일
├── js/
│   └── main.js      # 다크 모드, 햄버거 메뉴, GitHub API 연동, 폼 검증 로직
└── README.md        # 프로젝트 설명 문서
