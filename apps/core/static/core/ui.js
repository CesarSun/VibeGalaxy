// VibeGalaxy UI helpers (E-F3.4). No framework; works without it (progressive enhancement).
(() => {
  const root = document.documentElement;
  const KEY = "vg-theme";
  try { const saved = localStorage.getItem(KEY); if (saved) root.dataset.theme = saved; } catch (e) {}

  document.addEventListener("click", (event) => {
    const toggle = event.target.closest("[data-theme-toggle]");
    if (toggle) {
      const dark = root.dataset.theme
        ? root.dataset.theme === "dark"
        : matchMedia("(prefers-color-scheme: dark)").matches;
      root.dataset.theme = dark ? "light" : "dark";
      try { localStorage.setItem(KEY, root.dataset.theme); } catch (e) {}
      return;
    }
    const opener = event.target.closest("[data-dialog-open]");
    if (opener) { document.getElementById(opener.dataset.dialogOpen)?.showModal(); return; }
    const closer = event.target.closest("[data-dialog-close]");
    if (closer) { closer.closest("dialog")?.close(); return; }
    const dismiss = event.target.closest("[data-toast-close]");
    if (dismiss) { dismiss.closest(".vg-toast")?.remove(); return; }
    const pressed = event.target.closest("[data-toggle-pressed]");
    if (pressed) {
      const group = pressed.closest("[data-single]");
      if (group) group.querySelectorAll("[aria-pressed]").forEach((b) => b.setAttribute("aria-pressed", "false"));
      pressed.setAttribute("aria-pressed", String(group ? true : pressed.getAttribute("aria-pressed") !== "true"));
    }
  });

  // Close a modal by clicking its backdrop.
  document.addEventListener("click", (event) => {
    if (event.target instanceof HTMLDialogElement && event.target.open) event.target.close();
  });

  // Toasts leave after 6 s unless hovered or focused.
  document.querySelectorAll(".vg-toast[data-auto]").forEach((toast) => {
    let timer = setTimeout(() => toast.remove(), 6000);
    toast.addEventListener("mouseenter", () => clearTimeout(timer));
    toast.addEventListener("focusin", () => clearTimeout(timer));
  });
})();
