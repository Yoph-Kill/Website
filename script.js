/* Yoph shared behaviour: reveal, tilt, progress, palette search, random door. */
(() => {
  "use strict";

  const rootEl = document.querySelector("[data-site-root]");
  const root = rootEl ? JSON.parse(rootEl.textContent) : "";

  const $ = (sel, scope = document) => scope.querySelector(sel);
  const $$ = (sel, scope = document) => [...scope.querySelectorAll(sel)];

  /* ---------------------------------------------------------- reading bar */
  function progress() {
    const bar = $("[data-progress]");
    if (!bar) return;
    const max = document.documentElement.scrollHeight - window.innerHeight;
    const update = () => {
      bar.style.width = max > 0 ? `${Math.min(100, (window.scrollY / max) * 100)}%` : "0";
    };
    update();
    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
  }

  /* --------------------------------------------------------------- reveal */
  function reveal() {
    const items = $$(".reveal");
    if (!items.length) return;
    if (!("IntersectionObserver" in window)) {
      items.forEach((el) => el.classList.add("visible"));
      return;
    }
    const observer = new IntersectionObserver(
      (entries) => entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("visible");
          observer.unobserve(entry.target);
        }
      }),
      { threshold: 0.08, rootMargin: "0px 0px -40px 0px" }
    );
    items.forEach((el) => observer.observe(el));
  }

  /* ----------------------------------------------------------------- tilt */
  function tilt() {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    if (window.matchMedia("(hover: none)").matches) return;
    $$("[data-tilt], .tilt").forEach((card) => {
      card.addEventListener("pointermove", (event) => {
        const box = card.getBoundingClientRect();
        const x = (event.clientX - box.left) / box.width - 0.5;
        const y = (event.clientY - box.top) / box.height - 0.5;
        card.style.transform = `perspective(900px) rotateX(${y * -3}deg) rotateY(${x * 3}deg)`;
      });
      card.addEventListener("pointerleave", () => { card.style.transform = ""; });
    });
  }

  /* ------------------------------------------------------------ the index */
  let indexPromise = null;
  function searchIndex() {
    if (!indexPromise) {
      indexPromise = fetch(`${root}search-index.json`)
        .then((res) => (res.ok ? res.json() : []))
        .catch(() => []);
    }
    return indexPromise;
  }

  function score(item, query) {
    const haystack = `${item.title} ${item.short} ${item.kicker} ${item.wing} ${(item.tags || []).join(" ")} ${item.text}`.toLowerCase();
    const terms = query.toLowerCase().split(/\s+/).filter(Boolean);
    if (!terms.length) return 1;
    let total = 0;
    for (const term of terms) {
      const at = haystack.indexOf(term);
      if (at === -1) return 0;
      total += 10 + (item.title.toLowerCase().includes(term) ? 20 : 0) - Math.min(9, at / 200);
    }
    return total;
  }

  /* -------------------------------------------------------------- palette */
  function palette() {
    const dialog = $("[data-palette]");
    if (!dialog) return;
    const input = $("[data-palette-input]", dialog);
    const list = $("[data-palette-results]", dialog);
    let active = 0;
    let results = [];

    const draw = (items) => {
      results = items;
      active = 0;
      list.innerHTML = items.length
        ? items.map((item, i) => `<li><a href="${root}${item.href}" class="${i === 0 ? "active" : ""}" data-index="${i}"><span>${item.short || item.title}</span><span class="p-wing">${item.wing || ""}</span></a></li>`).join("")
        : '<li><p style="padding:14px;color:var(--faint);margin:0">nothing answers to that yet</p></li>';
    };

    const search = async (query) => {
      const data = await searchIndex();
      const ranked = data
        .map((item) => ({ item, s: score(item, query) }))
        .filter((entry) => entry.s > 0)
        .sort((a, b) => b.s - a.s)
        .slice(0, 9)
        .map((entry) => entry.item);
      draw(ranked.length ? ranked : query ? [] : data.slice(0, 9));
    };

    const move = (delta) => {
      const links = $$("a", list);
      if (!links.length) return;
      links[active]?.classList.remove("active");
      active = (active + delta + links.length) % links.length;
      links[active].classList.add("active");
      links[active].scrollIntoView({ block: "nearest" });
    };

    const open = () => {
      if (typeof dialog.showModal === "function") dialog.showModal();
      else dialog.setAttribute("open", "");
      input.value = "";
      search("");
      setTimeout(() => input.focus(), 30);
    };

    const close = () => {
      if (typeof dialog.close === "function") dialog.close();
      else dialog.removeAttribute("open");
    };

    $$("[data-palette-open]").forEach((btn) => btn.addEventListener("click", open));
    $$("[data-palette-close]").forEach((btn) => btn.addEventListener("click", close));
    dialog.addEventListener("click", (event) => { if (event.target === dialog) close(); });

    let timer = null;
    input.addEventListener("input", () => {
      clearTimeout(timer);
      timer = setTimeout(() => search(input.value.trim()), 90);
    });

    input.addEventListener("keydown", (event) => {
      if (event.key === "ArrowDown") { event.preventDefault(); move(1); }
      if (event.key === "ArrowUp") { event.preventDefault(); move(-1); }
      if (event.key === "Enter") {
        const link = $$("a", list)[active];
        if (link) { event.preventDefault(); window.location.href = link.href; }
      }
    });

    document.addEventListener("keydown", (event) => {
      const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName || "");
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        dialog.open ? close() : open();
      }
      if (event.key === "/" && !typing && !dialog.open) {
        event.preventDefault();
        open();
      }
    });
  }

  /* --------------------------------------------------------- random doors */
  async function randomDoor() {
    const buttons = $$("[data-random]");
    if (!buttons.length) return;
    const data = await searchIndex();
    const doors = data.filter((item) => !item.href.endsWith("index.html"));
    buttons.forEach((btn) => btn.addEventListener("click", () => {
      if (!doors.length) return;
      const pick = doors[Math.floor(Math.random() * doors.length)];
      window.location.href = `${root}${pick.href}`;
    }));
  }

  /* ------------------------------------------------------------ repaint */
  const palettes = [
    ["#8d7aff", "#ff6eb4", "#b6ff78"],
    ["#54d5c2", "#ff906b", "#e9ff91"],
    ["#6688ff", "#d06bff", "#9effd0"],
    ["#ff9f4d", "#ff5f91", "#dbff7a"],
    ["#7db3ff", "#fa7bce", "#baffdb"],
    ["#ffdf5d", "#ff6f9c", "#9df4ff"],
  ];
  function repaint() {
    $$("[data-shuffle-accent]").forEach((btn) => btn.addEventListener("click", () => {
      const pick = palettes[Math.floor(Math.random() * palettes.length)];
      document.body.style.setProperty("--glow", pick[0]);
      document.body.style.setProperty("--hot", pick[1]);
      document.body.style.setProperty("--acid", pick[2]);
      btn.textContent = "repainted";
      setTimeout(() => { btn.textContent = "repaint the room"; }, 1400);
    }));
  }

  /* --------------------------------------------------- room light switch */
  function roomLight() {
    $$("[data-room-light]").forEach((btn) => {
      const scene = $("[data-scene]");
      const status = $("[data-room-status]");
      if (!scene) return;
      btn.addEventListener("click", () => {
        scene.classList.toggle("lit");
        const on = scene.classList.contains("lit");
        btn.textContent = on ? "turn the small light off" : "turn on the small light";
        if (status) status.textContent = on ? (status.dataset.on || "the room has noticed") : (status.dataset.off || "the lamp is considering it");
      });
    });
  }

  /* ------------------------------------------------------------- rituals */
  function rituals() {
    const items = $$(".ritual");
    if (!items.length) return;
    const result = $("[data-ritual-result]");
    const counter = $("[data-ritual-counter]");
    const reset = $("[data-ritual-reset]");
    const update = () => {
      const done = items.filter((item) => item.classList.contains("done")).length;
      if (counter) counter.textContent = `${done} of ${items.length} gestures acknowledged`;
      if (result) {
        result.textContent = done === items.length
          ? "the room has accepted the offering"
          : done ? "something small has shifted" : "nothing has been completed";
      }
    };
    items.forEach((item) => item.addEventListener("click", () => {
      item.classList.toggle("done");
      const flag = item.querySelector("i");
      if (flag) flag.textContent = item.classList.contains("done") ? "accepted" : "not yet";
      update();
    }));
    if (reset) reset.addEventListener("click", () => {
      items.forEach((item) => {
        item.classList.remove("done");
        const flag = item.querySelector("i");
        if (flag) flag.textContent = "not yet";
      });
      update();
    });
    update();
  }

  /* --------------------------------------------------------------- misc */
  function misc() {
    $$("[data-year]").forEach((el) => { el.textContent = new Date().getFullYear(); });
    const clock = $("[data-clock]");
    if (clock) {
      const tick = () => {
        clock.textContent = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
      };
      tick();
      setInterval(tick, 1000);
    }
    $$("[data-utc]").forEach((el) => {
      const tick = () => { el.textContent = new Date().toISOString().slice(11, 19) + " UTC"; };
      tick();
      setInterval(tick, 1000);
    });
  }

  /* --------------------------------------------------------- local store */
  const store = {
    read(key, fallback) {
      try { return JSON.parse(localStorage.getItem(`yoph:${key}`)) ?? fallback; }
      catch { return fallback; }
    },
    write(key, value) {
      try { localStorage.setItem(`yoph:${key}`, JSON.stringify(value)); }
      catch { /* private mode, storage full, not our problem */ }
    },
  };

  document.addEventListener("DOMContentLoaded", () => {
    progress();
    reveal();
    tilt();
    palette();
    randomDoor();
    repaint();
    roomLight();
    rituals();
    misc();
  });

  window.yoph = { store, root, searchIndex };
})();
