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

  // Parts of a form that only matter for one answer: data-show-when="field=value" or "field!=value".
  document.querySelectorAll("form").forEach((form) => {
    const parts = form.querySelectorAll("[data-show-when]");
    if (!parts.length) return;
    const refresh = () => parts.forEach((part) => {
      const [, name, not, value] = part.dataset.showWhen.match(/^([^!=]+)(!?)=(.*)$/);
      part.hidden = (new FormData(form).get(name) === value) === (not === "!");
    });
    form.addEventListener("change", refresh);
    refresh();
  });

  // Fill a field with a text shown next to it (E-F4.3).
  document.querySelectorAll("[data-fill]").forEach((button) => {
    button.hidden = false;
    button.addEventListener("click", () => {
      const field = document.getElementById(button.dataset.fill);
      field.value = document.getElementById(button.dataset.from).textContent.trim();
      field.focus();
    });
  });

  // Copy a code; the button only appears where copying works.
  document.querySelectorAll("[data-copy]").forEach((button) => {
    if (!navigator.clipboard) return;
    button.hidden = false;
    button.addEventListener("click", async () => {
      try { await navigator.clipboard.writeText(document.getElementById(button.dataset.copy).textContent); } catch (e) { return; }
      const label = button.querySelector("span");
      const before = label.textContent;
      label.textContent = button.dataset.copied;
      setTimeout(() => { label.textContent = before; }, 2000);
    });
  });

  // Opening another site may take a few seconds: show that it is working.
  document.addEventListener("submit", (event) => {
    if (event.submitter && "busy" in event.submitter.dataset) event.submitter.setAttribute("aria-busy", "true");
  });
  window.addEventListener("pageshow", () => {
    document.querySelectorAll("[data-busy][aria-busy]").forEach((el) => el.removeAttribute("aria-busy"));
  });

  // Counting without cookies or IP (docs/04-arquitetura.md §8.2): the page comes from the cache,
  // so it tells the server itself that it was opened. Nothing is sent without sendBeacon.
  document.querySelectorAll("[data-vg-event]").forEach((el) => {
    if (!navigator.sendBeacon) return;
    const note = new URLSearchParams({ event: el.dataset.vgEvent, lang: document.documentElement.lang });
    if (el.dataset.vgTarget) note.set("target", el.dataset.vgTarget);
    if (el.dataset.vgQ) { note.set("q", el.dataset.vgQ); note.set("n", el.dataset.vgN || "0"); }
    navigator.sendBeacon(el.dataset.vgUrl, note);
  });

  // Save, follow and recommend on cached public pages (E-F4.8). The page asks afterwards what
  // is this person's; actions go with the token of their cookie. Without it (signed out, or no
  // script), the links lead to a small page that asks to sign in and confirms.
  const stateUrl = document.body.dataset.vgState;
  const toggles = [...document.querySelectorAll("[data-vg-toggle]")];
  const recButtons = [...document.querySelectorAll("[data-vg-recommend]")];
  const recForm = document.querySelector("[data-vg-recform]");
  const token = () => { const m = document.cookie.match(/(?:^|; )csrftoken=([^;]+)/); return m ? decodeURIComponent(m[1]) : ""; };
  let me = { signed_in: false };
  const paint = (el, on) => {
    el.setAttribute("role", "button");  // acts in place from now on; before, a plain link
    el.setAttribute("aria-pressed", on ? "true" : "false");
    const label = el.querySelector("[data-label]");
    if (label && el.dataset.on) label.textContent = on ? el.dataset.on : el.dataset.off;
  };
  const send = async (url, body) => {
    const response = await fetch(url, { method: "POST", body, credentials: "same-origin",
      headers: { "X-CSRFToken": token(), "X-Requested-With": "fetch" } });
    return { ok: response.ok, data: await response.json() };
  };
  const signIn = document.querySelector("[data-vg-signin]");
  if (stateUrl && (signIn || toggles.length || recButtons.length || document.querySelector("[data-vg-team]"))) {
    const keys = (kind) => [...new Set(toggles.filter((t) => t.dataset.vgToggle === kind).map((t) => t.dataset.vgKey))].join(",");
    const query = new URLSearchParams({ save: keys("save"), follow: keys("follow") });
    if (recForm) query.set("recommend", recForm.dataset.vgKey);
    fetch(`${stateUrl}?${query}`, { credentials: "same-origin" }).then((r) => r.json()).then((data) => {
      me = data;
      if (!me.signed_in) return;
      if (signIn) signIn.hidden = true;  // the Profile tab is the way in
      document.querySelectorAll("[data-vg-guest]").forEach((el) => { el.hidden = true; });
      toggles.forEach((t) => paint(t, (t.dataset.vgToggle === "save" ? me.saved : me.following).includes(t.dataset.vgKey)));
      if (me.unread_talks) document.querySelectorAll("[data-vg-unread]").forEach((el) => {
        el.querySelector(".vg-count").textContent = me.unread_talks > 9 ? "9+" : String(me.unread_talks);
        el.hidden = false;
      });
      if (me.team) document.querySelectorAll("[data-vg-team]").forEach((el) => { el.hidden = false; });
      if (recForm && me.recommendation) recForm.querySelector("textarea").value = me.recommendation.text;
    }).catch(() => {});
  }
  toggles.forEach((t) => t.addEventListener("click", async (event) => {
    if (!me.signed_in || !token()) return;  // the link asks to sign in
    event.preventDefault();
    try {
      const { ok, data } = await send(t.href);
      if (!ok) return;
      document.querySelectorAll(`[data-vg-toggle="${t.dataset.vgToggle}"][data-vg-key="${t.dataset.vgKey}"]`).forEach((el) => paint(el, data.on));
      if (typeof data.followers === "number") document.querySelectorAll(`[data-vg-followers="${t.dataset.vgKey}"]`).forEach((el) => {
        const n = data.followers;  // the cached page showed the old number
        el.textContent = (n === 0 ? el.dataset.zero : n === 1 ? el.dataset.one : el.dataset.other).replace(/\d+/, String(n));
      });
    } catch (e) { window.location.href = t.href; }
  }));
  toggles.forEach((t) => t.addEventListener("keydown", (event) => {
    if (event.key === " " && t.getAttribute("role") === "button") { event.preventDefault(); t.click(); }
  }));
  recButtons.forEach((b) => b.addEventListener("click", (event) => {
    if (!recForm || !me.signed_in || !token() || me.own) return;  // the link explains
    event.preventDefault();
    recForm.hidden = false;
    recForm.querySelector("textarea").focus();
  }));
  if (recForm) {
    const message = recForm.querySelector("[data-vg-msg]");
    recForm.querySelector("[data-vg-cancel]").addEventListener("click", () => { recForm.hidden = true; });
    recForm.addEventListener("submit", async (event) => {
      if (!token()) return;
      event.preventDefault();
      try {
        const { data } = await send(recForm.action, new FormData(recForm));
        message.textContent = data.message;
        message.className = data.ok ? "m-0 vg-help" : "m-0 vg-error";
        if (data.ok) {  // done: the form closes and the thanks stays beside the button
          recForm.hidden = true;
          const done = recForm.parentElement.querySelector("[data-vg-recdone]") || document.createElement("p");
          done.dataset.vgRecdone = "";
          done.setAttribute("role", "status");
          done.className = "m-0 vg-help";
          done.textContent = data.message;
          recForm.before(done);
        }
      } catch (e) { window.location.href = recForm.action; }
    });
  }

  // Public pages stay identical for everyone; what only the owner sees is fetched afterwards.
  // "See it as others do" adds ?as=visitor: the owner then sees exactly what a visitor sees.
  const asVisitor = new URLSearchParams(location.search).get("as") === "visitor";
  document.querySelectorAll("[data-owner-state]").forEach(async (el) => {
    if (asVisitor) return;
    try {
      const response = await fetch(el.dataset.ownerState, { credentials: "same-origin" });
      if (!(await response.json()).owner) return;
      el.hidden = false;
      document.querySelectorAll("[data-vg-contact]").forEach((b) => { b.hidden = true; });  // no talking to yourself
    } catch (e) {}
  });
  // Beta notice (E-F4.7): closed once, it comes back only when the legal texts change.
  const beta = document.querySelector("[data-vg-beta]");
  if (beta) {
    const betaKey = "vg-beta-closed";
    let closed = "";
    try { closed = localStorage.getItem(betaKey) || ""; } catch (e) {}
    if (closed !== beta.dataset.vgBeta) beta.hidden = false;
    beta.querySelector("[data-vg-beta-close]")?.addEventListener("click", () => {
      beta.hidden = true;
      try { localStorage.setItem(betaKey, beta.dataset.vgBeta); } catch (e) {}
    });
  }

  // Share (D-095): on a phone, the phone's own share sheet; elsewhere, the small menu.
  document.querySelectorAll("[data-vg-share]").forEach((box) => {
    const copy = box.querySelector("[data-vg-share-copy]");
    if (copy && navigator.clipboard) {
      copy.hidden = false;
      copy.addEventListener("click", async () => {
        try { await navigator.clipboard.writeText(box.dataset.url); } catch (e) { return; }
        const label = copy.querySelector("span");
        const before = label.textContent;
        label.textContent = copy.dataset.copied;
        setTimeout(() => { label.textContent = before; box.open = false; }, 1500);
      });
    }
    box.querySelector("summary").addEventListener("click", (event) => {
      if (!navigator.share || !window.matchMedia("(pointer: coarse)").matches) return;
      event.preventDefault();
      navigator.share({ title: box.dataset.title, url: box.dataset.url }).catch(() => {});
    });
  });
  document.addEventListener("click", (event) => {
    document.querySelectorAll("[data-vg-share][open]").forEach((box) => { if (!box.contains(event.target)) box.open = false; });
  });
  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;
    document.querySelectorAll("[data-vg-share][open]").forEach((box) => { box.open = false; box.querySelector("summary").focus(); });
  });

  // Welcome strip on Explore (D-095): only for visitors (data-vg-guest); closed once, it stays closed.
  const welcome = document.querySelector("[data-vg-welcome]");
  if (welcome) {
    const welcomeKey = "vg-welcome-closed";
    try { if (localStorage.getItem(welcomeKey)) welcome.hidden = true; } catch (e) {}
    welcome.querySelector("[data-vg-welcome-close]")?.addEventListener("click", () => {
      welcome.hidden = true;
      try { localStorage.setItem(welcomeKey, "1"); } catch (e) {}
    });
    welcome.querySelector("[data-vg-find]")?.addEventListener("click", (event) => {
      const field = [...document.querySelectorAll('input[type="search"]')].find((el) => el.offsetParent !== null);
      if (!field) return;
      event.preventDefault();
      field.focus();
      field.scrollIntoView({ block: "center" });
    });
  }

  // "Feedback" button (E-F4.7): opens the dialog; without JavaScript the link opens the page.
  const fbDialog = document.getElementById("vg-feedback");
  const fbForm = fbDialog?.querySelector("[data-vg-feedback-form]");
  if (fbDialog && fbForm && typeof fbDialog.showModal === "function") {
    const fields = fbForm.querySelector("[data-vg-feedback-fields]");
    const msg = fbForm.querySelector("[data-vg-feedback-msg]");
    const sendBtn = fbForm.querySelector("[data-vg-feedback-send]");
    const reset = () => {
      fbForm.reset();
      fields.hidden = false; sendBtn.hidden = false;
      msg.textContent = ""; msg.className = "m-0";
      fbForm.querySelector("[data-vg-path]").value = location.pathname;
      fbForm.querySelector("[data-vg-path-label]").textContent = location.pathname;
    };
    document.addEventListener("click", (event) => {
      const opener = event.target.closest("[data-vg-feedback]");
      if (!opener) return;
      event.preventDefault();
      reset();
      fbDialog.showModal();
      if (!token()) fetch(fbForm.action, { credentials: "same-origin" }).catch(() => {});  // gets the form cookie
    });
    fbForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      if (!fbForm.querySelector("input[name=mood]:checked")) {
        msg.textContent = fbForm.dataset.moodMissing || "";
        msg.className = "m-0 vg-error";
        fbForm.querySelector("input[name=mood]").focus();
        return;
      }
      sendBtn.disabled = true;
      try {
        if (!token()) await fetch(fbForm.action, { credentials: "same-origin" });
        const { ok, data } = await send(fbForm.action, new FormData(fbForm));
        msg.textContent = data.message;
        msg.className = ok ? "m-0 vg-help" : "m-0 vg-error";
        if (ok) { fields.hidden = true; sendBtn.hidden = true; }
      } catch (e) {
        window.location.href = `${fbForm.action}?from=${encodeURIComponent(location.pathname)}`;
      } finally { sendBtn.disabled = false; }
    });
  }
  // "Talk to the maker" (D-092): signed in, the dialog opens on the page; otherwise the link
  // leads to sign in and to a page with the same form.
  const ctDialog = document.getElementById("vg-contact");
  const ctForm = ctDialog?.querySelector("[data-vg-contact-form]");
  if (ctDialog && ctForm && typeof ctDialog.showModal === "function") {
    const fields = ctForm.querySelector("[data-vg-contact-fields]");
    const msg = ctForm.querySelector("[data-vg-contact-msg]");
    const sendBtn = ctForm.querySelector("[data-vg-contact-send]");
    document.addEventListener("click", (event) => {
      const opener = event.target.closest("[data-vg-contact]");
      if (!opener || !me.signed_in || !token()) return;
      event.preventDefault();
      if (!fields.hidden) { msg.textContent = ""; msg.className = "m-0"; }
      ctDialog.showModal();
    });
    ctForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      sendBtn.disabled = true;
      try {
        const { ok, data } = await send(ctForm.action, new FormData(ctForm));
        msg.textContent = data.message;
        msg.className = ok ? "m-0 vg-help" : "m-0 vg-error";
        if (ok && data.url) { window.location.href = data.url; return; }  // the new conversation
        if (ok) { fields.hidden = true; sendBtn.hidden = true; ctForm.reset(); }
      } catch (e) {
        window.location.href = ctForm.action;
      } finally { sendBtn.disabled = false; }
    });
  }
  // Rotating highlight on Explore (D-095): every 7 s, stops on hover or focus, pause button, swipe by scrolling.
  document.querySelectorAll("[data-vg-carousel]").forEach((box) => {
    const track = box.querySelector("[data-vg-track]");
    const slides = [...track.children];
    const dots = [...box.querySelectorAll("[data-vg-dot]")];
    const pauseBtn = box.querySelector("[data-vg-pause]");
    if (slides.length < 2) return;
    const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    let index = 0, stopped = still, held = false, timer = 0;
    const show = (i) => { index = (i + slides.length) % slides.length; track.scrollTo({ left: slides[index].offsetLeft, behavior: still ? "auto" : "smooth" }); };
    const mark = () => {
      dots.forEach((d, i) => d.setAttribute("aria-current", i === index ? "true" : "false"));
      slides.forEach((s, i) => { s.inert = i !== index; });
    };
    const tick = () => { clearTimeout(timer); if (!stopped && !held && !document.hidden) timer = setTimeout(() => { show(index + 1); tick(); }, 7000); };
    const paintPause = () => {
      if (!pauseBtn) return;
      pauseBtn.querySelector("span").textContent = stopped ? pauseBtn.dataset.play : pauseBtn.dataset.stop;
      pauseBtn.querySelector("use")?.setAttribute("href", pauseBtn.querySelector("use").getAttribute("href").replace(/#(pause|play)$/, stopped ? "#play" : "#pause"));
    };
    track.addEventListener("scroll", () => {
      const i = Math.round(track.scrollLeft / track.clientWidth);
      if (i !== index && i >= 0 && i < slides.length) { index = i; mark(); }
    }, { passive: true });
    box.querySelector("[data-vg-prev]")?.addEventListener("click", () => { show(index - 1); tick(); });
    box.querySelector("[data-vg-next]")?.addEventListener("click", () => { show(index + 1); tick(); });
    dots.forEach((d, i) => d.addEventListener("click", () => { show(i); tick(); }));
    pauseBtn?.addEventListener("click", () => { stopped = !stopped; paintPause(); tick(); });
    box.addEventListener("mouseenter", () => { held = true; tick(); });
    box.addEventListener("mouseleave", () => { held = false; tick(); });
    box.addEventListener("focusin", () => { held = true; tick(); });
    box.addEventListener("focusout", (e) => { if (!box.contains(e.relatedTarget)) { held = false; tick(); } });
    document.addEventListener("visibilitychange", tick);
    mark(); paintPause(); tick();
  });
})();
