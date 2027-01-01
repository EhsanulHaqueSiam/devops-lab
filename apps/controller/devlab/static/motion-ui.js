(() => {
  if (!window.Motion) {
    return;
  }
  const { animate, stagger } = window.Motion;
  const root = document.documentElement;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const ease = [0.23, 1, 0.32, 1];
  const spring = { type: "spring", duration: 0.25, bounce: 0.14 };
  const active = new WeakMap();

  function play(element, frames, options = {}) {
    if (!element || root.hasAttribute("data-keyboard") || reduced.matches) {
      return;
    }
    active.get(element)?.cancel();
    const animation = animate(element, frames, { duration: 0.2, ease, ...options });
    active.set(element, animation);
  }
  function reveal(element, distance = 8, options = {}) {
    play(element, { opacity: [0.2, 1], transform: ["translateY(" + distance + "px)", "translateY(0px)"] }, options);
  }
  function pop(element) {
    play(element, { transform: ["scale(0.94)", "scale(1)"] }, spring);
  }
  function sequence(elements) {
    const delay = stagger(0.04, { ease });
    elements.forEach((el, i) => reveal(el, i === 0 ? 12 : 8, { delay: delay(Math.min(i, 4), 5) }));
  }

  function firstVisit() {
    const key = "dl:seen:" + (document.querySelector(".workbench") ? "workspace" : location.pathname);
    try {
      if (sessionStorage.getItem(key)) {
        return false;
      }
      sessionStorage.setItem(key, "1");
      return true;
    } catch {
      return false;
    }
  }

  const first = firstVisit();
  if (first && !location.hash) {
    reveal(document.querySelector(".feature .lab-art, .preview-overview .lab-art"), 8, { duration: 0.5 });
    sequence(document.querySelectorAll(".feature h1, .feature .featured-tools, .feature-actions"));
    reveal(document.querySelector(".study-heading, .auth-panel, .workspace-title"), 10, { delay: 0.06 });
    sequence(document.querySelectorAll(".study-list > li:nth-child(-n+4), .study-tracks a"));
    const segments = document.querySelectorAll(".segments a");
    segments.forEach((el, i) => play(el, { transform: ["scaleY(0.2)", "scaleY(1)"] },
      { duration: 0.16, delay: 0.1 * i / segments.length }));
  }

  const wave = document.querySelector(".signal-wave");
  if (wave) {
    const lines = Array.from(wave.querySelectorAll("path"));
    function sweep() {
      if (reduced.matches || root.hasAttribute("data-keyboard")) {
        return;
      }
      lines.forEach((line, i) => {
        play(line, { pathLength: [0.02, 1], opacity: [0.25, 1] },
          { duration: 0.65, delay: 0.18 * (i / lines.length) ** 2 });
      });
    }
    const observer = new IntersectionObserver(entries => {
      if (!entries.some(entry => entry.isIntersecting)) {
        return;
      }
      observer.disconnect();
      sweep();
    }, { threshold: 0.2 });
    observer.observe(wave);
    const signal = wave.closest(".signal");
    signal.addEventListener("pointerenter", event => {
      if (event.pointerType === "mouse" && matchMedia("(hover:hover) and (pointer:fine)").matches) {
        play(wave, { transform: ["translateX(0)", "translateX(-2%)", "translateX(0)"] }, { duration: 0.5 });
      }
    });
  }

  const gallery = document.querySelector(".preview-grid");
  if (first && gallery && !gallery.hidden) {
    sequence(gallery.querySelectorAll(".preview-card"));
  }
  document.getElementById("stage-switch")?.addEventListener("path-change", event => {
    if (event.detail === gallery) {
      sequence(gallery.querySelectorAll(".preview-card"));
    } else {
      reveal(event.detail, 12, { duration: 0.25 });
    }
  });
  function trace(diagram, end) {
    let delay = 0;
    for (const node of diagram.querySelectorAll(".diagram-node")) {
      play(node.firstElementChild, { transform: ["scale(1)", "scale(1.22)", "scale(1)"] },
        { duration: 0.25, delay });
      if (node === end) {
        break;
      }
      const link = node.nextElementSibling;
      if (!link) {
        break;
      }
      const failed = link.hasAttribute("data-failed");
      const beam = link.querySelector(".trace");
      const length = link.clientWidth * (failed ? 0.5 : 1);
      play(beam, {
        transform: ["translateX(0px)", "translateX(" + length + "px)"],
        opacity: [0, 1, 1, 0],
      }, { duration: 0.25, delay: delay + 0.06, ease: "linear" });
      delay += 0.27;
      if (failed) {
        play(diagram.querySelector(".fault-text"), {
          transform: ["translateX(0px)", "translateX(5px)", "translateX(-3px)", "translateX(0px)"],
        }, { delay, duration: 0.25 });
        break;
      }
    }
  }
  const diagram = document.querySelector(".diagram");
  if (diagram) {
    for (const link of diagram.querySelectorAll(".diagram-link")) {
      const beam = document.createElement("i");
      beam.className = "trace";
      link.append(beam);
    }
    diagram.addEventListener("click", (event) => {
      const selected = event.target.closest(".diagram-node");
      if (!selected) {
        return;
      }
      if (selected.getAttribute("aria-expanded") === "true") {
        trace(diagram, selected);
        reveal(diagram.querySelector("figcaption"), 6);
      }
    });
    if (first && !diagram.closest("[hidden]")) {
      trace(diagram);
    }
    const replay = diagram.querySelector(".trace-path");
    if (replay) {
      const syncReplay = () => { replay.hidden = reduced.matches; };
      syncReplay();
      reduced.addEventListener("change", syncReplay);
      replay.addEventListener("click", () => {
        if (root.hasAttribute("data-keyboard")) {
          const fault = diagram.querySelector("[data-failed]");
          const node = fault ? fault.nextElementSibling : diagram.querySelector(".diagram-node");
          if (node.getAttribute("aria-expanded") !== "true") {
            node.click();
          }
          node.focus();
          return;
        }
        trace(diagram);
      });
    }
  }

  for (const list of document.querySelectorAll(".workspace-tabs")) {
    list.addEventListener("click", event => {
      const target = event.target.closest('[role="tab"]');
      const current = list.querySelector('[aria-selected="true"]');
      if (!current || !target || current === target || !event.detail) {
        return;
      }
      const offset = current.offsetLeft - target.offsetLeft;
      const ratio = current.offsetWidth / target.offsetWidth;
      play(target.querySelector(".tab-underline"), {
        transform: ["translateX(" + offset + "px) scaleX(" + ratio + ")", "translateX(0px) scaleX(1)"],
      }, spring);
      const panel = document.getElementById(target.getAttribute("aria-controls"));
      if (target.dataset.tab !== "terminal") {
        reveal(panel, 5, { duration: 0.15 });
      }
      if (diagram && panel.contains(diagram)) {
        trace(diagram);
      }
    }, true);
  }

  document.addEventListener("toggle", ({ target }) => {
    if (!target.open) {
      return;
    }
    if (target.matches(".stage")) {
      pop(target.querySelector(".stage-symbol"));
    }
    if (target.matches("dialog")) {
      play(target, { transform: ["translateY(12px) scale(0.96)", "translateY(0px) scale(1)"], opacity: [0.15, 1] },
        { duration: 0.25 });
    }
  }, true);
  document.body.addEventListener("htmx:afterSwap", ({ detail }) => {
    const panel = detail.target;
    if (panel.id === "check-result") {
      sequence(panel.querySelectorAll(".check-summary, .checklist li"));
      pop(document.getElementById("checks-tab-badge"));
    } else if (panel.id === "preflight") {
      sequence(panel.querySelectorAll(".host-row"));
    }
  });
  document.getElementById("compose-practice")?.addEventListener("submit", () => {
    sequence(document.querySelectorAll("#compose-practice label small, #practice-result"));
  });
  const catalog = document.getElementById("catalog");
  if (catalog) {
    new MutationObserver(changes => {
      for (const change of changes) {
        for (const node of change.addedNodes) {
          if (node.nodeType === 1 && node.matches(".lab-preview")) {
            reveal(node, 10);
          }
        }
      }
    }).observe(catalog, { childList: true, subtree: true });
  }
  const score = document.getElementById("nav-xp");
  if (score) {
    new MutationObserver(() => pop(score)).observe(score, { childList: true });
  }
})();
