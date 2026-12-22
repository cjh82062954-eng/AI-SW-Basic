const GITHUB_USERNAME = "cjh82062954-eng";
const THEME_STORAGE_KEY = "portfolio_theme";
const SCROLL_NAV_THRESHOLD = 60;
const SCROLL_TOP_THRESHOLD = 300;
const OBSERVER_THRESHOLD = 0.2;

// cjh82062954@gmail.com 으로 바로 수신되는 FormSubmit AJAX 엔드포인트
const FORM_ENDPOINT = "https://formsubmit.co/ajax/cjh82062954@gmail.com";

const state = {
  theme: "light",
  isMenuOpen: false,
  projectsStatus: "idle", // "idle" | "loading" | "success" | "error" | "empty"
  projects: [],
  errorMessage: "",
  isSubmitting: false,
};

const htmlElement = document.documentElement;
const siteHeader = document.querySelector(".site-header");
const hamburgerBtn = document.querySelector("#hamburgerBtn");
const navMenu = document.querySelector("#navMenu");
const navLinks = document.querySelectorAll(".nav-link");
const themeToggleBtn = document.querySelector("#themeToggleBtn");
const themeLabel = document.querySelector("#themeLabel");
const scrollTopBtn = document.querySelector("#scrollTopBtn");
const projectsStatusEl = document.querySelector("#projectsStatus");
const projectsGridEl = document.querySelector("#projectsGrid");
const contactForm = document.querySelector("#contactForm");
const submitBtn = contactForm ? contactForm.querySelector('button[type="submit"]') : null;
const nameInput = document.querySelector("#userName");
const emailInput = document.querySelector("#userEmail");
const messageInput = document.querySelector("#userMessage");
const nameErrorEl = document.querySelector("#nameError");
const emailErrorEl = document.querySelector("#emailError");
const messageErrorEl = document.querySelector("#messageError");
const formSuccessEl = document.querySelector("#formSuccess");
const currentYearEl = document.querySelector("#currentYear");

// 1. Theme State & LocalStorage
const applyTheme = (nextTheme) => {
  state.theme = nextTheme;
  htmlElement.setAttribute("data-theme", nextTheme);
  localStorage.setItem(THEME_STORAGE_KEY, nextTheme);

  const iconEl = themeToggleBtn.querySelector("i");
  if (nextTheme === "dark") {
    themeLabel.textContent = "라이트 모드";
    if (iconEl) {
      iconEl.classList.remove("fa-moon");
      iconEl.classList.add("fa-sun");
    }
  } else {
    themeLabel.textContent = "다크 모드";
    if (iconEl) {
      iconEl.classList.remove("fa-sun");
      iconEl.classList.add("fa-moon");
    }
  }
};

const initTheme = () => {
  const savedTheme = localStorage.getItem(THEME_STORAGE_KEY);
  const initialTheme = savedTheme === "dark" ? "dark" : "light";
  applyTheme(initialTheme);
};

// 2. Hamburger Menu Toggle
const setMenuOpen = (isOpen) => {
  state.isMenuOpen = isOpen;
  navMenu.classList.toggle("active", isOpen);
  hamburgerBtn.setAttribute("aria-expanded", String(isOpen));
};

// 3. Smooth Scroll
const handleSmoothScroll = (event) => {
  const targetId = event.currentTarget.getAttribute("href");
  if (!targetId || !targetId.startsWith("#")) return;

  const targetSection = document.querySelector(targetId);
  if (!targetSection) return;

  event.preventDefault();
  targetSection.scrollIntoView({ behavior: "smooth" });
  setMenuOpen(false);
};

// 4. Scroll Events (Header Style & Scroll Top Button)
const handleScroll = () => {
  const currentScrollY = window.scrollY;
  siteHeader.classList.toggle("scrolled", currentScrollY >= SCROLL_NAV_THRESHOLD);
  scrollTopBtn.classList.toggle("visible", currentScrollY >= SCROLL_TOP_THRESHOLD);
};

// 5. Scroll Animation (Intersection Observer)
const initScrollReveal = () => {
  const targets = document.querySelectorAll(".section, .skill-card");
  targets.forEach((el) => el.classList.add("reveal"));

  const observer = new IntersectionObserver(
    (entries, obs) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          obs.unobserve(entry.target);
        }
      });
    },
    { threshold: OBSERVER_THRESHOLD }
  );

  targets.forEach((el) => observer.observe(el));
};

// 6. GitHub API Fetch & Render States
const renderProjectsView = () => {
  const { projectsStatus, projects, errorMessage } = state;

  projectsStatusEl.innerHTML = "";
  projectsGridEl.innerHTML = "";

  if (projectsStatus === "loading") {
    projectsStatusEl.innerHTML = '<p class="status-message">로딩 중...</p>';
    return;
  }

  if (projectsStatus === "error") {
    projectsStatusEl.innerHTML = `
      <div class="status-message status-error">
        <p>${errorMessage || "프로젝트를 불러올 수 없습니다"}</p>
        <button type="button" id="retryProjectsBtn" class="btn btn-secondary retry-btn">재시도</button>
      </div>
    `;
    const retryBtn = document.querySelector("#retryProjectsBtn");
    if (retryBtn) {
      retryBtn.addEventListener("click", () => {
        fetchGitHubProjects();
      });
    }
    return;
  }

  if (projectsStatus === "empty") {
    projectsStatusEl.innerHTML = '<p class="status-message">표시할 프로젝트가 없습니다</p>';
    return;
  }

  const cardsHtml = projects
    .map((repo) => {
      const {
        name,
        description,
        language,
        stargazers_count: stars,
        html_url: url,
      } = repo;

      return `
        <article class="project-card">
          <div>
            <h3 class="project-title">${name}</h3>
            <p class="project-desc">${description || "설명이 없는 저장소입니다."}</p>
          </div>
          <div>
            <div class="project-meta">
              <span>${language || "기타"}</span>
              <span><i class="fa-solid fa-star" aria-hidden="true"></i> ${stars}</span>
            </div>
            <a href="${url}" target="_blank" rel="noopener noreferrer" class="project-link">
              GitHub에서 보기 →
            </a>
          </div>
        </article>
      `;
    })
    .join("");

  projectsGridEl.innerHTML = cardsHtml;
};

const fetchGitHubProjects = async () => {
  state.projectsStatus = "loading";
  state.errorMessage = "";
  renderProjectsView();

  try {
    const endpoint = `https://api.github.com/users/${GITHUB_USERNAME}/repos?sort=updated&per_page=9`;
    const response = await fetch(endpoint);

    if (!response.ok) {
      throw new Error(`프로젝트를 불러올 수 없습니다 (상태 코드: ${response.status})`);
    }

    const data = await response.json();

    if (!Array.isArray(data) || data.length === 0) {
      state.projects = [];
      state.projectsStatus = "empty";
      renderProjectsView();
      return;
    }

    state.projects = data;
    state.projectsStatus = "success";
    renderProjectsView();
  } catch (error) {
    state.projects = [];
    state.projectsStatus = "error";
    state.errorMessage = error.message || "프로젝트를 불러올 수 없습니다";
    renderProjectsView();
  }
};

// 7. Form Validation & Real Email Delivery
const isValidEmail = (value) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);

const validateName = () => {
  const value = nameInput.value.trim();
  if (!value) {
    nameInput.classList.add("invalid");
    nameErrorEl.textContent = "이름을 입력해주세요.";
    return false;
  }
  nameInput.classList.remove("invalid");
  nameErrorEl.textContent = "";
  return true;
};

const validateEmail = () => {
  const value = emailInput.value.trim();
  if (!value) {
    emailInput.classList.add("invalid");
    emailErrorEl.textContent = "이메일을 입력해주세요.";
    return false;
  }
  if (!isValidEmail(value)) {
    emailInput.classList.add("invalid");
    emailErrorEl.textContent = "올바른 이메일 형식을 입력해주세요.";
    return false;
  }
  emailInput.classList.remove("invalid");
  emailErrorEl.textContent = "";
  return true;
};

const validateMessage = () => {
  const value = messageInput.value.trim();
  if (!value) {
    messageInput.classList.add("invalid");
    messageErrorEl.textContent = "메시지를 입력해주세요.";
    return false;
  }
  messageInput.classList.remove("invalid");
  messageErrorEl.textContent = "";
  return true;
};

const setSubmittingState = (submitting) => {
  state.isSubmitting = submitting;
  if (submitBtn) {
    submitBtn.disabled = submitting;
  }
};

const handleFormSubmit = async (event) => {
  event.preventDefault();
  if (state.isSubmitting) return;

  formSuccessEl.textContent = "";
  formSuccessEl.style.color = "";

  const isNameValid = validateName();
  const isEmailValid = validateEmail();
  const isMessageValid = validateMessage();

  if (!isNameValid || !isEmailValid || !isMessageValid) {
    return;
  }

  const payload = {
    name: nameInput.value.trim(),
    email: emailInput.value.trim(),
    message: messageInput.value.trim(),
    _subject: `[포트폴리오 문의] ${nameInput.value.trim()}님으로부터 온 메시지`,
    _captcha: "false",
  };

  setSubmittingState(true);
  formSuccessEl.style.color = "";
  formSuccessEl.textContent = "이메일을 전송 중입니다...";

  try {
    const response = await fetch(FORM_ENDPOINT, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
      },
      body: JSON.stringify(payload),
    });

    const data = await response.json().catch(() => ({}));

    if (response.ok && (data.success === "true" || data.success === true || response.status === 200)) {
      formSuccessEl.style.color = "";
      formSuccessEl.textContent = "문의가 정상적으로 발송되었습니다.";
      contactForm.reset();
    } else {
      formSuccessEl.style.color = "#d93025";
      formSuccessEl.textContent =
        data.message || "메일 발송에 실패했습니다. 잠시 후 다시 시도해주세요.";
    }
  } catch (error) {
    formSuccessEl.style.color = "#d93025";
    formSuccessEl.textContent = "네트워크 오류로 메일을 보내지 못했습니다. 잠시 후 다시 시도해주세요.";
  } finally {
    setSubmittingState(false);
  }
};

// Event Listeners
themeToggleBtn.addEventListener("click", () => {
  const nextTheme = state.theme === "light" ? "dark" : "light";
  applyTheme(nextTheme);
});

hamburgerBtn.addEventListener("click", () => {
  setMenuOpen(!state.isMenuOpen);
});

navLinks.forEach((link) => {
  link.addEventListener("click", handleSmoothScroll);
});

window.addEventListener("scroll", handleScroll);

scrollTopBtn.addEventListener("click", () => {
  window.scrollTo({ top: 0, behavior: "smooth" });
});

nameInput.addEventListener("input", validateName);
emailInput.addEventListener("input", validateEmail);
messageInput.addEventListener("input", validateMessage);
contactForm.addEventListener("submit", handleFormSubmit);

// Initial Boot
currentYearEl.textContent = String(new Date().getFullYear());
initTheme();
handleScroll();
initScrollReveal();
fetchGitHubProjects();
// js update
