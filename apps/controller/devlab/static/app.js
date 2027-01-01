document.addEventListener("keydown", () => { document.documentElement.dataset.keyboard = ""; }, true);
document.addEventListener("pointerdown", () => { delete document.documentElement.dataset.keyboard; }, true);

const themeButton = document.getElementById("theme-toggle");
function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  themeButton.dataset.requested = theme;
  document.querySelector('meta[name="theme-color"]').content = theme === "light" ? "#ffffff" : "#000000";
  themeButton.title = theme === "light" ? "Use dark theme" : "Use white theme";
  themeButton.setAttribute("aria-label", themeButton.title);
}
setTheme(document.documentElement.dataset.theme || "dark");
let themeTransition;
themeButton.addEventListener("click", event => {
  // Navigation can cancel the snapshot before its asynchronous update runs.
  const next = themeButton.dataset.requested === "light" ? "dark" : "light";
  themeButton.dataset.requested = next;
  window.devlabPreferences.set("dl:theme", next);
  const apply = () => setTheme(themeButton.dataset.requested);
  if (!document.startViewTransition || !event.detail || matchMedia("(prefers-reduced-motion: reduce)").matches) {
    apply();
    return;
  }
  const bounds = themeButton.getBoundingClientRect();
  document.documentElement.style.setProperty("--theme-x", bounds.left + bounds.width / 2 + "px");
  document.documentElement.style.setProperty("--theme-y", bounds.top + bounds.height / 2 + "px");
  themeTransition?.skipTransition();
  document.documentElement.dataset.themeReveal = "";
  const transition = document.startViewTransition(apply);
  themeTransition = transition;
  // A second toggle can skip the snapshot before it becomes ready.
  transition.ready.catch(() => {});
  const clearReveal = () => {
    if (themeTransition === transition) {
      delete document.documentElement.dataset.themeReveal;
    }
  };
  void transition.finished.then(clearReveal, clearReveal);
});
window.addEventListener("storage", event => {
  if (event.key === "dl:theme") {
    setTheme(event.newValue === "light" ? "light" : "dark");
  }
});

function focusSearch() {
  const field = document.querySelector(".library-fields input[type=search]");
  if (field) {
    field.focus();
  }
  return Boolean(field);
}
window.addEventListener("pageshow", () => {
  if (location.hash === "#search") {
    focusSearch();
  }
  setTheme(window.devlabPreferences.get("dl:theme") === "light" ? "light" : "dark");
});
window.addEventListener("hashchange", () => {
  if (location.hash === "#search") {
    focusSearch();
  }
});
document.addEventListener("keydown", event => {
  if (event.key !== "/" || event.ctrlKey || event.metaKey || event.altKey || event.defaultPrevented ||
      event.target.closest("input, textarea, select, [contenteditable], .xterm, dialog") ||
      document.querySelector("dialog[open]")) {
    return;
  }
  event.preventDefault();
  if (!focusSearch()) {
    location.assign("/labs#search");
  }
});

const menu = document.getElementById("more-nav");
const toggle = document.getElementById("nav-toggle");

function setMenu(open) {
  toggle.setAttribute("aria-expanded", String(open));
  menu.hidden = !open;
}
toggle.addEventListener("click", (event) => {
  const open = menu.hidden;
  setMenu(open);
  if (open && event.detail === 0) {
    Array.from(menu.querySelectorAll("a")).find(link => link.offsetWidth)?.focus();
  }
});
document.addEventListener("click", (event) => {
  if (!toggle.contains(event.target) && !menu.contains(event.target)) {
    setMenu(false);
  }
});
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && !menu.hidden) {
    setMenu(false);
    toggle.focus();
  }
});
document.addEventListener("focusin", (event) => {
  if (!menu.contains(event.target) && event.target !== toggle) {
    setMenu(false);
  }
});

let scoreRequest;
async function refreshScore({ detail }) {
  if (!detail.successful || detail.requestConfig.verb !== "post") {
    return;
  }
  if (!/\/(objectives|topics)\/|\/check$/.test(detail.requestConfig.path)) {
    return;
  }
  scoreRequest?.abort();
  scoreRequest = new AbortController();
  let rewards;
  try {
    const response = await fetch("/api/rewards", { signal: scoreRequest.signal });
    if (!response.ok) {
      return;
    }
    rewards = await response.json();
  } catch {
    return;
  }
  document.getElementById("nav-xp").textContent = rewards.xp + " XP";
}
document.body.addEventListener("htmx:afterRequest", event => {
  void refreshScore(event);
});

window.addEventListener("pageswap", event => {
  const destination = event.activation?.entry?.url;
  if (!event.viewTransition) {
    return;
  }
  if (!destination || document.documentElement.hasAttribute("data-keyboard") ||
      !new URL(destination).pathname.startsWith("/labs/") ||
      matchMedia("(prefers-reduced-motion: reduce)").matches) {
    event.viewTransition.skipTransition();
  }
});
