// Lab workbench: xterm.js SSH terminal, Copy/Run code blocks, middle-pane tabs,
// progressive hints, and live status strip.
(function () {
  "use strict";

  const bench = document.querySelector(".workbench");
  if (!bench) {
    return;
  }
  const labId = bench.dataset.lab;
  const stateEl = document.getElementById("term-state");
  const dotEl = document.getElementById("term-dot");
  const resEl = document.getElementById("res");
  const connectBtn = document.getElementById("term-connect");
  const termContainer = document.getElementById("terminal");

  // ---- Terminal setup ------------------------------------------------
  let fontSize = 13.5;
  try {
    const saved = Number.parseFloat(localStorage.getItem("devlab-term-font") || "13.5");
    if (saved >= 11 && saved <= 22) {
      fontSize = saved;
    }
  } catch {
    // Keep the default font size when storage is blocked.
  }

  const term = new window.Terminal({
    cursorBlink: true,
    convertEol: false,
    fontFamily: '"JetBrains Mono", "Cascadia Code", ui-monospace, Menlo, Consolas, monospace',
    fontSize,
    theme: { background: "#0b1120", foreground: "#e2e8f0", cursor: "#6366f1" },
  });
  const fit = new window.FitAddon.FitAddon();
  term.loadAddon(fit);
  term.open(termContainer);
  const safeFit = () => {
    try {
      fit.fit();
    } catch {
      // The terminal can be hidden during layout. ResizeObserver retries the fit.
    }
  };
  safeFit();
  term.writeln("\u001b[90mLab ready. Select Start lab to boot the VM.\u001b[0m");

  let ws = null;
  let canConnect = false;
  let userDisconnected = false;

  function setStatus(text, dotMode, resMode) {
    if (stateEl) {
      stateEl.textContent = text;
    }
    if (dotEl) {
      dotEl.className = "dot" + (dotMode ? " " + dotMode : "");
    }
    if (resEl) {
      resEl.className = "res" + (resMode ? " " + resMode : "");
    }
  }

  function updateButton() {
    const open = ws && ws.readyState <= WebSocket.OPEN;
    connectBtn.disabled = !canConnect && !open;
    connectBtn.textContent = open ? "Disconnect" : "Connect";
  }

  function send(msg) {
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify(msg));
      return true;
    }
    return false;
  }

  function connect() {
    if (ws && ws.readyState <= WebSocket.OPEN) {
      return;
    }
    safeFit();
    const proto = location.protocol === "https:" ? "wss" : "ws";
    const url = `${proto}://${location.host}/ws/labs/${encodeURIComponent(labId)}/terminal?cols=${term.cols}&rows=${term.rows}`;
    ws = new WebSocket(url);
    ws.binaryType = "arraybuffer";
    setStatus("Connecting to VM…", "busy", "");
    updateButton();
    ws.onopen = () => { setStatus("Connected. Work through the guide, then click Check my work.", "ok", ""); updateButton(); term.focus(); };
    ws.onmessage = (ev) => {
      term.write(typeof ev.data === "string" ? ev.data : new Uint8Array(ev.data));
    };
    ws.onclose = () => { setStatus("Terminal disconnected.", "", ""); ws = null; updateButton(); };
    ws.onerror = () => setStatus("Terminal connection error.", "fail", "fail");
  }

  function disconnect() {
    if (ws) {
      ws.close();
    }
  }

  term.onData((data) => send({ type: "input", data }));
  term.onResize(({ cols, rows }) => send({ type: "resize", cols, rows }));
  window.addEventListener("resize", safeFit);
  if (typeof ResizeObserver !== "undefined") {
    new ResizeObserver(safeFit).observe(termContainer);
  }

  connectBtn.addEventListener("click", () => {
    userDisconnected = !!ws;
    if (ws) {
      disconnect();
    } else {
      connect();
    }
  });

  function setFontSize(next) {
    fontSize = Math.max(11, Math.min(22, next));
    term.options.fontSize = fontSize;
    safeFit();
    try {
      localStorage.setItem("devlab-term-font", String(fontSize));
    } catch {
      // The new size still applies to this session.
    }
  }
  const fontDown = document.getElementById("term-font-down");
  const fontUp = document.getElementById("term-font-up");
  const clearBtn = document.getElementById("term-clear");
  if (fontDown) {
    fontDown.addEventListener("click", () => setFontSize(fontSize - 1));
  }
  if (fontUp) {
    fontUp.addEventListener("click", () => setFontSize(fontSize + 1));
  }
  if (clearBtn) {
    clearBtn.addEventListener("click", () => { term.clear(); term.focus(); });
  }

  // ---- Middle-pane tabs (Guide / Checks / Hints / Logs) --------------
  const tabBtns = document.querySelectorAll(".pane-tab[data-tab]");
  const tabPanels = document.querySelectorAll(".tab-panel[data-panel]");
  function activateTab(name) {
    tabBtns.forEach((b) => b.classList.toggle("on", b.dataset.tab === name));
    tabPanels.forEach((p) => p.classList.toggle("active", p.dataset.panel === name));
  }
  tabBtns.forEach((b) => b.addEventListener("click", () => activateTab(b.dataset.tab)));

  // ---- Right-pane tabs (Terminal / VS Code / Browser) & Fullscreen ---
  const rightBtns = document.querySelectorAll(".tw-tab[data-right-tab]");
  const termPane = document.getElementById("terminal-pane");
  const vscodePane = document.getElementById("vscode-pane");
  const browserPane = document.getElementById("browser-pane");
  const fsBtn = document.getElementById("tw-fullscreen");
  function activateRightTab(name) {
    rightBtns.forEach((b) => b.classList.toggle("on", b.dataset.rightTab === name));
    if (termPane) {
      termPane.hidden = name !== "terminal";
    }
    if (vscodePane) {
      vscodePane.hidden = name !== "vscode";
    }
    if (browserPane) {
      browserPane.hidden = name !== "browser";
    }
    if (name === "terminal") { setTimeout(safeFit, 20); term.focus(); }
  }
  rightBtns.forEach((b) => b.addEventListener("click", () => activateRightTab(b.dataset.rightTab)));

  // One-click "Open :PORT" from the Tools tab switches to Browser tab & loads port
  document.body.addEventListener("click", (ev) => {
    const btn = ev.target.closest("[data-open-browser-port]");
    if (!btn || !browserPane || !window.htmx) {
      return;
    }
    const port = btn.dataset.openBrowserPort;
    const path = btn.dataset.openBrowserPath || "/";
    activateRightTab("browser");
    window.htmx.ajax("POST", `/labs/${encodeURIComponent(labId)}/browser/open`, {
      values: { port, path },
      target: "#browser-pane",
      swap: "innerHTML",
    });
  });

  function setFullscreen(on) {
    bench.classList.toggle("tw-fullscreen", on);
    if (fsBtn) {
      fsBtn.textContent = on ? "✕ Exit Fullscreen" : "⛶ Fullscreen";
    }
    setTimeout(safeFit, 40);
  }
  if (fsBtn) {
    fsBtn.addEventListener("click", () => setFullscreen(!bench.classList.contains("tw-fullscreen")));
  }

  // ---- Progressive hints ---------------------------------------------
  const revealBtn = document.getElementById("reveal-hint");
  if (revealBtn) {
    revealBtn.addEventListener("click", () => {
      const next = document.querySelector("#hint-list .hint-card[hidden]");
      if (next) {
        next.hidden = false;
      }
      if (!document.querySelector("#hint-list .hint-card[hidden]")) {
        revealBtn.hidden = true;
      }
    });
  }

  // ---- Deep Linux Command Reference search & category filter ---------
  const cmdSearch = document.getElementById("cmd-search");
  const cmdCats = document.getElementById("cmd-cats");
  const cmdCards = document.querySelectorAll("#cmd-list .cmd-card");
  const cmdCount = document.getElementById("cmd-count");
  if (cmdSearch && cmdCards.length) {
    let activeCat = "all";
    function filterCommands() {
      const q = cmdSearch.value.trim().toLowerCase();
      let shown = 0;
      cmdCards.forEach((card) => {
        const catOk = activeCat === "all" || card.dataset.cat === activeCat;
        const textOk = !q || (card.dataset.search || "").includes(q);
        const visible = catOk && textOk;
        card.hidden = !visible;
        if (visible) {
          shown++;
          if (q && shown <= 3) {
            card.open = true;
          }
        }
      });
      if (cmdCount) {
        cmdCount.textContent = `Showing ${shown} of ${cmdCards.length} commands`;
      }
    }
    cmdSearch.addEventListener("input", filterCommands);
    if (cmdCats) {
      cmdCats.addEventListener("click", (ev) => {
        const btn = ev.target.closest(".cmd-cat");
        if (!btn) {
          return;
        }
        activeCat = btn.dataset.cat;
        cmdCats.querySelectorAll(".cmd-cat").forEach((b) => b.classList.toggle("on", b === btn));
        filterCommands();
      });
    }
  }

  // ---- Copy & Run buttons on markdown code blocks --------------------
  document.querySelectorAll(".markdown pre").forEach((pre) => {
    const code = pre.querySelector("code");
    if (!code) {
      return;
    }
    const cls = code.className || "";
    const runnable = /\blanguage-(bash|sh|shell|zsh)\b/.test(cls);

    const wrap = document.createElement("div");
    wrap.className = "code-block";
    pre.parentNode.insertBefore(wrap, pre);
    wrap.append(pre);

    const bar = document.createElement("div");
    bar.className = "code-actions";

    const copyBtn = document.createElement("button");
    copyBtn.type = "button";
    copyBtn.className = "code-btn";
    copyBtn.textContent = "Copy";
    async function copyCode() {
      try {
        await navigator.clipboard.writeText(code.textContent);
        copyBtn.textContent = "Copied!";
      } catch {
        copyBtn.textContent = "Failed";
      }
      setTimeout(() => { copyBtn.textContent = "Copy"; }, 1400);
    }
    copyBtn.addEventListener("click", () => {
      void copyCode();
    });
    bar.append(copyBtn);

    if (runnable) {
      const runBtn = document.createElement("button");
      runBtn.type = "button";
      runBtn.className = "code-btn run";
      runBtn.textContent = "▶ Run";
      runBtn.title = "Send command to the live terminal";
      runBtn.addEventListener("click", () => {
        const text = code.textContent.trim();
        if (!text) {
          return;
        }
        if (send({ type: "input", data: text + "\r" })) {
          activateRightTab("terminal");
          term.focus();
          runBtn.textContent = "Sent ✓";
        } else {
          runBtn.textContent = "Start VM first";
        }
        setTimeout(() => { runBtn.textContent = "▶ Run"; }, 1500);
      });
      bar.append(runBtn);
    }

    wrap.append(bar);
  });

  // ---- htmx lifecycle hooks ------------------------------------------
  document.body.addEventListener("htmx:beforeRequest", (ev) => {
    if (ev.detail.target && ev.detail.target.id === "check-result") {
      activateTab("checks");
      ev.detail.target.innerHTML = '<p class="muted">Running checks inside the VM…</p>';
      setStatus("Running checks inside the VM…", "busy", "");
    }
    if (ev.detail.target && ev.detail.target.id === "job" && ev.detail.requestConfig && ev.detail.requestConfig.verb === "post") {
      activateTab("logs");
      setStatus("Running VM operation… see Logs tab.", "busy", "");
    }
  });

  document.body.addEventListener("htmx:afterSwap", (ev) => {
    const target = ev.detail.target;
    if (target.id === "status") {
      const row = target.querySelector(".status-row");
      canConnect = row && row.dataset.terminal === "1";
      if (canConnect && !ws && !userDisconnected) {
        connect();
      }
      if (!canConnect && ws && row && row.dataset.state !== "running") {
        disconnect();
      }
      updateButton();
    }
    if (target.id === "job") {
      const log = target.querySelector(".log");
      if (log) {
        log.scrollTop = log.scrollHeight;
      }
    }
    if (target.id === "check-result") {
      const summary = target.querySelector(".check-summary");
      const badge = document.getElementById("checks-tab-badge");
      if (summary) {
        const p = Number(summary.dataset.passed || 0);
        const t = Number(summary.dataset.total || 0);
        if (badge && t > 0) {
          badge.textContent = `${p}/${t}`;
        }
        if (t > 0 && p === t) {
          setStatus(`Lab passed! All ${t} checks succeeded.`, "ok", "pass");
        } else if (t > 0) {
          setStatus(`${p} of ${t} checks passed. See Checks tab for hints.`, "fail", "fail");
        }
      }
    }
  });
})();
