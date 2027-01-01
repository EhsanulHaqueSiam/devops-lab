(() => {
  "use strict";

  const bench = document.querySelector(".workbench");
  if (!bench) {
    return;
  }
  const byId = document.getElementById.bind(document);
  const labURL = "/labs/" + encodeURIComponent(bench.dataset.lab);
  const fullscreen = byId("tw-fullscreen");
  const consolePane = bench.querySelector(".console");
  const status = byId("status");

  document.addEventListener("click", (ev) => {
    const index = byId("workspace-index");
    if (ev.target.closest("#open-index")) {
      index.showModal();
      index.querySelector('[aria-current="page"]')?.scrollIntoView({ block: "center" });
    }
    if (ev.target === index) {
      index.close();
    }
  });

  function showTab(name) {
    const tab = byId("tab-" + name);
    for (const button of tab.parentNode.querySelectorAll('[role="tab"]')) {
      const active = button === tab;
      button.setAttribute("aria-selected", String(active));
      button.tabIndex = active ? 0 : -1;
      byId(button.getAttribute("aria-controls")).hidden = !active;
    }
    if (name === "terminal") {
      fitTerminal();
    }
    if (tab.closest(".console") && matchMedia("(max-width: 760px)").matches) {
      consolePane.scrollIntoView({ block: "nearest" });
    }
  }

  for (const list of bench.querySelectorAll('[role="tablist"]')) {
    const tabs = Array.from(list.querySelectorAll('[role="tab"]'));
    for (const tab of tabs) {
      tab.addEventListener("click", () => showTab(tab.dataset.tab));
    }
    list.addEventListener("keydown", (ev) => {
      const current = tabs.indexOf(ev.target);
      const next = {
        ArrowLeft: (current + tabs.length - 1) % tabs.length,
        ArrowRight: (current + 1) % tabs.length,
        Home: 0,
        End: tabs.length - 1,
      }[ev.key];
      if (next === undefined) {
        return;
      }
      ev.preventDefault();
      tabs[next].focus();
      tabs[next].click();
    });
  }

  function followFragment() {
    byId("tab-" + location.hash.slice(1))?.click();
  }
  window.addEventListener("hashchange", followFragment);

  function toggleFullscreen() {
    const active = consolePane.classList.toggle("expanded");
    fullscreen.setAttribute("aria-pressed", String(active));
    fullscreen.title = active ? "Exit full screen" : "Full screen";
    bench.querySelector(".lesson").inert = active;
    document.querySelector(".workspace-title").inert = active;
    document.querySelector(".site-header").inert = active;
    fitTerminal();
  }
  fullscreen.addEventListener("click", toggleFullscreen);
  document.addEventListener("keydown", (ev) => {
    if (ev.key !== "Escape" || ev.shiftKey) {
      return;
    }
    if (consolePane.classList.contains("expanded")) {
      toggleFullscreen();
    }
    const options = status.querySelector("details[open]");
    if (options) {
      options.open = false;
      options.querySelector("summary").focus();
    }
  });
  document.addEventListener("click", (ev) => {
    const options = status.querySelector("details[open]");
    if (options && !options.contains(ev.target)) {
      options.open = false;
    }
  });

  const nextCheck = byId("guide-failure");
  nextCheck.addEventListener("click", () => {
    showTab("checks");
    byId("tab-checks").focus();
    byId("checks-pane").querySelector("li.fail")?.scrollIntoView({ block: "nearest" });
  });

  function syncDiagram() {
    const fault = bench.querySelector(".fault-text");
    if (!fault) {
      return;
    }
    const result = byId("check-result");
    const apiFailed = result.querySelector('.pass[data-check="Port 8080 answers"]') &&
      result.querySelector('.fail[data-check="nginx reaches the API"]');
    const link = fault.parentElement.querySelector(".diagram-link");
    link.toggleAttribute("data-failed", Boolean(apiFailed));
    fault.hidden = !apiFailed;
    fault.textContent = apiFailed ? "Last check: nginx → Python API failed" : "";
  }
  syncDiagram();

  function serviceLogsButton(node) {
    const logs = document.createElement("button");
    logs.type = "button";
    const label = "View " + node.querySelector(".node-name").textContent + " logs in terminal";
    logs.textContent = label;
    logs.addEventListener("click", () => {
      const command = "cd ~/app && docker compose logs --tail 30 " + node.dataset.service;
      if (!send({ type: "input", data: command + "\r" })) {
        logs.textContent = canConnect ? "Connect the terminal first" : "Start the VM to view logs";
        return;
      }
      logs.textContent = label;
      showTab("terminal");
      term.focus();
    });
    return logs;
  }

  for (const diagram of bench.querySelectorAll(".diagram")) {
    const caption = diagram.querySelector("figcaption");
    diagram.addEventListener("click", (ev) => {
      const selected = ev.target.closest(".diagram-node");
      if (!selected) {
        return;
      }
      const expand = selected.getAttribute("aria-expanded") !== "true";
      for (const node of diagram.querySelectorAll(".diagram-node")) {
        node.setAttribute("aria-expanded", String(expand && node === selected));
      }
      caption.hidden = !expand;
      caption.textContent = expand ? selected.dataset.note : "";
      if (expand && selected.dataset.service) {
        caption.append(serviceLogsButton(selected));
      }
    });
  }

  const reveal = byId("reveal-hint");
  reveal?.addEventListener("click", () => {
    const next = byId("hint-list").querySelector("li[hidden]");
    if (!next) {
      return;
    }
    next.hidden = false;
    reveal.hidden = !next.nextElementSibling;
    next.scrollIntoView({ block: "nearest" });
  });

  const search = byId("cmd-search");
  if (search) {
    const category = byId("cmd-category");
    const commands = Array.from(byId("cmd-list").querySelectorAll("details"), (item) => ({
      item, text: (item.textContent + " " + item.dataset.cat).toLowerCase(),
    }));
    function filterCommands() {
      const query = search.value.trim().toLowerCase();
      let matches = 0;
      for (const { item, text } of commands) {
        item.hidden = (category.value && item.dataset.cat !== category.value) || !text.includes(query);
        if (!item.hidden) {
          matches += 1;
        }
        item.open = !item.hidden && query.length > 0 && matches <= 3;
      }
      byId("cmd-count").textContent = matches ? matches + " of " + commands.length + " commands"
        : "No commands match. Try another term or category.";
    }
    search.addEventListener("input", filterCommands);
    category.addEventListener("change", filterCommands);
  }

  const terminal = byId("terminal");
  const connectBtn = byId("term-connect");
  const state = byId("term-state");
  const empty = byId("term-empty");
  let term;
  let fit;
  let socket;
  let canConnect = false;
  const keys = bench.querySelector(".term-keys");
  const sequences = { "Ctrl+C": "\u0003", Tab: "\t", Esc: "\u001b", Left: "\u001b[D", Up: "\u001b[A", Down: "\u001b[B", Right: "\u001b[C" };
  keys.addEventListener("click", event => {
    const button = event.target.closest("[data-key]");
    if (!button) {
      return;
    }
    send({ type: "input", data: sequences[button.dataset.key] });
    term.focus();
  });

  function fitTerminal() {
    if (terminal.clientWidth && terminal.clientHeight) {
      fit?.fit();
    }
  }

  function send(message) {
    if (socket?.readyState !== WebSocket.OPEN) {
      return false;
    }
    socket.send(JSON.stringify(message));
    return true;
  }

  function connect() {
    if (!term || !canConnect || socket) {
      return;
    }
    fitTerminal();
    const url = new URL("/ws" + labURL + "/terminal", location.href);
    url.protocol = location.protocol === "https:" ? "wss:" : "ws:";
    url.search = new URLSearchParams({ cols: term.cols, rows: term.rows });
    socket = new WebSocket(url);
    socket.binaryType = "arraybuffer";
    empty.hidden = true;
    state.textContent = "Connecting…";
    connectBtn.textContent = "Disconnect";
    socket.onopen = () => {
      keys.hidden = false;
      state.classList.add("connected");
      state.textContent = "Connected via SSH";
      if (!byId("terminal-pane").hidden && !matchMedia("(pointer: coarse)").matches) {
        term.focus();
      }
    };
    socket.onmessage = (ev) => {
      term.write(typeof ev.data === "string" ? ev.data : new Uint8Array(ev.data));
    };
    socket.onclose = () => {
      keys.hidden = true;
      socket = null;
      connectBtn.textContent = "Connect";
      state.classList.remove("connected");
      state.textContent = "Disconnected";
    };
  }

  function initTerminal() {
    const saved = Number(window.devlabPreferences.get("devlab-term-font"));
    let fontSize = saved >= 11 && saved <= 22 ? saved : 14;
    const styles = getComputedStyle(terminal);
    const mint = styles.getPropertyValue("--mint").trim();
    term = new window.Terminal({
      fontFamily: styles.getPropertyValue("--mono").trim(),
      fontSize,
      lineHeight: 1.25,
      theme: {
        background: "#080b0f", foreground: "#e0e5e4", cursor: mint, brightGreen: mint,
        brightBlack: "#99a3b2", red: "#ff8e79", brightRed: "#ff9887",
        blue: "#89baff", brightBlue: "#9dcaff",
      },
    });
    fit = new window.FitAddon.FitAddon();
    term.attachCustomKeyEventHandler((event) => {
      if (event.key !== "Escape" || !event.shiftKey) {
        return true;
      }
      event.preventDefault();
      if (event.type === "keydown") {
        byId("tab-terminal").focus();
      }
      return false;
    });
    term.loadAddon(fit);
    term.open(terminal);
    fitTerminal();
    new ResizeObserver(fitTerminal).observe(terminal);
    void document.fonts.ready.then(fitTerminal);
    term.onData((data) => send({ type: "input", data }));
    term.onResize(({ cols, rows }) => send({ type: "resize", cols, rows }));
    connectBtn.addEventListener("click", () => socket ? socket.close() : connect());
    byId("term-clear").addEventListener("click", () => {
      term.clear();
      term.focus();
    });
    function resizeText(change) {
      fontSize = Math.max(11, Math.min(22, fontSize + change));
      term.options.fontSize = fontSize;
      fitTerminal();
      window.devlabPreferences.set("devlab-term-font", String(fontSize));
    }
    byId("term-font-down").addEventListener("click", () => resizeText(-1));
    byId("term-font-up").addEventListener("click", () => resizeText(1));
  }

  if (window.Terminal && window.FitAddon) {
    initTerminal();
  } else {
    byId("term-help").textContent = "Terminal assets unavailable. Run python scripts/vendor_assets.py on the host, then reload.";
    state.textContent = "Terminal unavailable";
    for (const button of bench.querySelectorAll(".term-actions button")) {
      button.disabled = true;
    }
  }

  function addAction(bar, label, action) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = label;
    async function performAction() {
      try {
        button.textContent = await action();
      } catch {
        button.textContent = label + " failed";
      }
      setTimeout(() => { button.textContent = label; }, 1600);
    }
    button.addEventListener("click", () => {
      void performAction();
    });
    bar.append(button);
  }

  for (const pre of bench.querySelectorAll(".markdown pre")) {
    const code = pre.querySelector("code");
    if (!code) {
      continue;
    }
    const block = document.createElement("div");
    block.className = "code-block";
    pre.before(block);
    const bar = document.createElement("div");
    bar.className = "code-actions";
    block.append(bar, pre);
    addAction(bar, "Copy", async () => {
      await navigator.clipboard.writeText(code.textContent);
      return "Copied";
    });
    if (term && /\blanguage-(bash|sh|shell|zsh)\b/.test(code.className)) {
      addAction(bar, "Run", () => {
        if (!send({ type: "input", data: code.textContent.trim() + "\r" })) {
          return canConnect ? "Connect first" : "Start lab first";
        }
        showTab("terminal");
        term.focus();
        return "Sent";
      });
    }
  }

  if (!window.htmx) {
    status.textContent = "VM controls unavailable. Run python scripts/vendor_assets.py and reload.";
    for (const tab of bench.querySelectorAll('[role="tab"][hx-get]')) {
      byId(tab.getAttribute("aria-controls")).textContent = "Install the offline assets to open this panel.";
    }
    byId("job").textContent = "Logs unavailable.";
  }

  bench.addEventListener("click", (ev) => {
    if (ev.target.closest("#browser-reload")) {
      const frame = byId("browser-frame");
      frame.setAttribute("src", frame.src);
    }
    const preview = ev.target.closest("[data-open-browser-port]");
    if (!preview) {
      return;
    }
    const values = { port: preview.dataset.openBrowserPort, path: preview.dataset.openBrowserPath };
    showTab("browser");
    window.htmx.ajax("POST", labURL + "/browser/open", { values, target: "#browser-pane", swap: "innerHTML" });
  });

  document.body.addEventListener("htmx:beforeRequest", (ev) => {
    const { target, requestConfig } = ev.detail;
    if (target.id === "check-result") {
      showTab("checks");
      target.textContent = "Running checks in the VM…";
      if (matchMedia("(max-width: 760px)").matches) {
        target.scrollIntoView({ block: "nearest" });
      }
    }
    if (target.id === "job" && requestConfig.verb === "post") {
      const menu = status.querySelector("details[open]");
      if (menu) {
        menu.open = false;
      }
      showTab("logs");
      target.textContent = "Waiting for the VM…";
    }
    if (target === status && (status.querySelector("details[open]") ||
        byId("check-result").classList.contains("htmx-request"))) {
      ev.preventDefault();
    }
  });

  let previousStatus;
  document.body.addEventListener("htmx:beforeSwap", ({ detail }) => {
    if (detail.target === status && previousStatus === detail.xhr.responseText) {
      detail.shouldSwap = false;
    }
  });

  function updateStatus() {
    const row = status.querySelector(".status-row");
    const previous = canConnect;
    canConnect = row?.dataset.terminal === "1";
    connectBtn.disabled = !canConnect || !term;
    if (canConnect && !previous) {
      connect();
    }
    if (!canConnect && row?.dataset.state !== "running") {
      socket?.close();
      empty.hidden = false;
    }
    if (previous !== canConnect) {
      for (const key of ["tools", "browser", "vscode"]) {
        if (!byId(key + "-pane").hidden) {
          byId("tab-" + key).click();
        }
      }
    }
  }
  updateStatus();

  document.body.addEventListener("htmx:afterSwap", (ev) => {
    const target = ev.detail.target;
    if (target === status) {
      previousStatus = ev.detail.xhr.responseText;
      updateStatus();
    }
    if (target.id === "job") {
      const log = target.querySelector(".log");
      if (log) {
        log.scrollTop = log.scrollHeight;
      }
      const job = target.querySelector("[data-job-status]");
      if (job?.dataset.jobStatus === "succeeded" && ["start", "reset"].includes(job.dataset.jobAction)
          && !byId("logs-pane").hidden) {
        showTab("terminal");
      }
    }
    if (target.id === "check-result") {
      const summary = target.querySelector(".check-summary");
      if (!summary) {
        return;
      }
      const { passed, total } = summary.dataset;
      if (Number(total)) {
        syncDiagram();
        byId("checks-tab-badge").textContent = passed + "/" + total;
        const failed = target.querySelector(".checklist li.fail strong");
        nextCheck.hidden = !failed;
        nextCheck.querySelector("b").textContent = failed?.textContent || "";
      }
      if (Number(total) && passed === total) {
        byId("lab-complete").hidden = false;
        const current = byId("workspace-index").querySelector('a[aria-current="page"][href^="/labs/"]');
        if (current) {
          const passed = current.querySelector("small") || document.createElement("small");
          passed.textContent = "Passed";
          current.append(passed);
        }
      }
    }
  });

  function requestFailed(ev) {
    const { target, xhr } = ev.detail;
    if (!target?.closest(".workspace")) {
      return;
    }
    if (target.matches("form")) {
      const message = target.querySelector('[role="alert"]') || document.createElement("span");
      message.setAttribute("role", "alert");
      message.textContent = "Could not save your progress. Try again.";
      target.append(message);
      return;
    }
    if (target === status) {
      previousStatus = undefined;
    }
    target.textContent = xhr?.status === 409
      ? "A VM operation is still running. Wait for it to finish and try again."
      : "The local controller could not complete this request. Try again.";
  }
  document.body.addEventListener("htmx:responseError", requestFailed);
  document.body.addEventListener("htmx:sendError", requestFailed);

  // htmx processes tab endpoints on DOMContentLoaded.
  document.addEventListener("DOMContentLoaded", followFragment);
})();
