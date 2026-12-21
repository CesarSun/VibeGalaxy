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

  // Live preview of a profile form (E-F4.1): inputs with data-preview-source update [data-preview].
  document.querySelectorAll("[data-vg-preview]").forEach((form) => {
    const out = (key) => document.querySelectorAll(`[data-preview="${key}"]`);
    const initials = (text) => text.trim().split(/\s+/).filter(Boolean).slice(0, 2).map((w) => w[0]).join("").toUpperCase();
    form.addEventListener("input", (event) => {
      const field = event.target.closest("[data-preview-source]");
      if (!field) return;
      const key = field.dataset.previewSource;
      const value = field.type === "radio" ? field.dataset.label : field.value;
      out(key).forEach((el) => { el.textContent = key === "handle" ? value.trim().replace(/^@/, "").toLowerCase() || "…" : value; });
      if (key === "name") out("initials").forEach((el) => { el.textContent = initials(value); });
      document.querySelectorAll(`[data-preview-sep="${key}"]`).forEach((el) => { el.textContent = value.trim() ? " · " : ""; });
    });
    // Photo: shows the chosen file (or the initials when removing) before saving.
    const input = form.querySelector("[data-photo-input]");
    const remove = form.querySelector("[data-photo-remove]");
    const images = document.querySelectorAll("[data-preview-photo]");
    const saved = images.length ? images[0].getAttribute("src") : null;
    let chosen = null;
    const showPhoto = () => {
      if (chosen) URL.revokeObjectURL(chosen);
      const file = input.files[0];
      chosen = file ? URL.createObjectURL(file) : null;
      const src = chosen || (remove && remove.checked ? null : saved);
      images.forEach((img) => { img.hidden = !src; if (src) img.src = src; });
      out("initials").forEach((el) => { el.hidden = Boolean(src); });
    };
    if (input) input.addEventListener("change", showPhoto);
    if (remove) remove.addEventListener("change", showPhoto);
  });

  // Address availability while typing; the server validates again on submit.
  document.querySelectorAll("[data-handle-check]").forEach((input) => {
    const msg = document.getElementById(input.getAttribute("aria-describedby"));
    const initial = input.value.trim().toLowerCase();
    let timer;
    input.addEventListener("input", () => {
      clearTimeout(timer);
      timer = setTimeout(async () => {
        const value = input.value.trim().replace(/^@/, "");
        if (!value || value.toLowerCase() === initial) return;
        try {
          const response = await fetch(`${input.dataset.handleCheck}?h=${encodeURIComponent(value)}`, { credentials: "same-origin" });
          const data = await response.json();
          input.setAttribute("aria-invalid", String(!data.ok));
          if (msg) { msg.className = data.ok ? "vg-help" : "vg-error"; msg.textContent = data.ok ? msg.dataset.okText || "✓" : data.message; }
        } catch (e) {}
      }, 350);
    });
  });

  // Public pages stay identical for everyone; what only the owner sees is fetched afterwards.
  document.querySelectorAll("[data-owner-state]").forEach(async (el) => {
    try {
      const response = await fetch(el.dataset.ownerState, { credentials: "same-origin" });
      if ((await response.json()).owner) el.hidden = false;
    } catch (e) {}
  });
})();
