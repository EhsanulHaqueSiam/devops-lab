(() => {
  const form = document.getElementById("compose-practice");
  const result = document.getElementById("practice-result");
  const rules = {
    ports: ["8080:80", "nginx listens on port 80. Put the VM port first.", "The VM forwards port 8080 to nginx on port 80."],
    bind: ["0.0.0.0", "Loopback is private to the API container. Listen on all IPv4 interfaces.", "The API accepts connections from nginx."],
    redis: ["redis", "Use the Compose service name. Localhost is the API container itself.", "Compose resolves the Redis service by name."],
  };

  document.getElementById("try-practice").addEventListener("click", () => {
    document.getElementById("tab-practice").click();
    form.elements.namedItem("ports").focus();
  });

  for (const input of form.querySelectorAll("input")) {
    const note = document.getElementById(input.name + "-note");
    const initial = note.textContent;
    const clear = () => {
      delete input.parentElement.dataset.pass;
      input.removeAttribute("aria-invalid");
      note.textContent = initial;
      result.textContent = "";
    };
    input.addEventListener("input", clear);
    form.addEventListener("reset", clear);
  }
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    let passed = 0;
    for (const [key, [expected, hint, success]] of Object.entries(rules)) {
      const input = form.elements.namedItem(key);
      const correct = input.value.trim() === expected;
      input.parentElement.dataset.pass = String(correct);
      input.setAttribute("aria-invalid", String(!correct));
      document.getElementById(key + "-note").textContent = correct ? "Correct. " + success : "Try again. " + hint;
      if (correct) {
        passed++;
      }
    }
    result.textContent = passed === 3 ? "All three settings are correct. To earn lab credit, apply the changes in the VM and run the checks."
      : passed + " of 3 settings are correct.";
    result.className = passed === 3 ? "ok" : "muted";
    form.querySelector('[aria-invalid="true"]')?.focus();
    result.scrollIntoView({ block: "nearest" });
  });
})();
