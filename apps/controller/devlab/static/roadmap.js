const drawer = document.getElementById("topic-drawer");
let opener;
document.body.addEventListener("htmx:afterSwap", ({ detail }) => {
  if (detail.target.id !== "drawer-body") {
    return;
  }
  if (!drawer.open) {
    opener = detail.requestConfig.elt.id;
    drawer.showModal();
  } else {
    drawer.querySelector('[aria-pressed="true"]')?.focus();
  }
});
drawer.addEventListener("close", () => document.getElementById(opener)?.focus());
drawer.addEventListener("click", (event) => {
  if (event.target !== drawer) {
    return;
  }
  const rect = drawer.getBoundingClientRect();
  if (event.clientX < rect.left || event.clientX > rect.right ||
      event.clientY < rect.top || event.clientY > rect.bottom) {
    drawer.close();
  }
});

const stageList = document.getElementById("stages");
const switcher = document.getElementById("stage-switch");
const cards = document.querySelector(".preview-grid");
const label = switcher.querySelector("span");
const fullLabel = label.textContent;

function selectView() {
  const selected = document.getElementById(location.hash.slice(1));
  const stage = selected?.matches(".stage") ? selected : null;
  const full = Boolean(stage || selected === stageList);
  stageList.hidden = !full;
  cards.hidden = full;
  switcher.setAttribute("aria-expanded", String(full));
  switcher.href = full ? "#previews" : "#stages";
  label.textContent = full ? "Lab previews" : fullLabel;
  if (stage) {
    stage.open = true;
    stage.scrollIntoView({ block: "start" });
  }
}

switcher.addEventListener("click", event => {
  if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) {
    return;
  }
  event.preventDefault();
  history.pushState(null, "", switcher.hash);
  selectView();
  switcher.dispatchEvent(new CustomEvent("path-change", { detail: stageList.hidden ? cards : stageList }));
});
window.addEventListener("hashchange", selectView);
selectView();
for (const stage of stageList.querySelectorAll(".stage")) {
  stage.addEventListener("toggle", () => {
    if (stageList.hidden) {
      return;
    }
    if (stage.open && stage.matches(":focus-within")) {
      history.replaceState(null, "", "#" + stage.id);
    } else if (!stage.open && location.hash === "#" + stage.id) {
      history.replaceState(null, "", "#stages");
    }
  });
}

const machine = document.getElementById("machine-state");
async function refreshMachine() {
  if (!machine || document.hidden) {
    return;
  }
  try {
    const response = await fetch("/api/labs/" + encodeURIComponent(machine.dataset.lab) + "/status");
    if (!response.ok) {
      throw new Error();
    }
    const { state, busy } = await response.json();
    const labels = { not_created: "Offline", running: "Running", stopped: "Stopped", saved: "Suspended", aborted: "Aborted" };
    machine.textContent = busy ? "Working…" : labels[state] || "Unknown";
    machine.classList.toggle("running", !busy && state === "running");
  } catch {
    machine.textContent = "Unavailable";
    machine.classList.remove("running");
  }
}
function requestMachineStatus() {
  void refreshMachine();
}
window.addEventListener("pageshow", requestMachineStatus);
document.addEventListener("visibilitychange", requestMachineStatus);
