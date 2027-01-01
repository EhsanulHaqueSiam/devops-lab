// Roadmap slide-over drawer controller.
(function () {
  "use strict";

  const drawer = document.getElementById("topic-drawer");
  const backdrop = document.getElementById("drawer-backdrop");
  const closeBtn = document.getElementById("drawer-close");
  if (!drawer) {
    return;
  }

  function openDrawer() {
    drawer.hidden = false;
    if (backdrop) {
      backdrop.hidden = false;
    }
  }

  function closeDrawer() {
    drawer.hidden = true;
    if (backdrop) {
      backdrop.hidden = true;
    }
  }

  document.body.addEventListener("htmx:afterSwap", (ev) => {
    if (ev.detail.target && ev.detail.target.id === "drawer-body") {
      openDrawer();
    }
  });

  if (closeBtn) {
    closeBtn.addEventListener("click", closeDrawer);
  }
  if (backdrop) {
    backdrop.addEventListener("click", closeDrawer);
  }
  document.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape" && !drawer.hidden) {
      closeDrawer();
    }
  });
})();
