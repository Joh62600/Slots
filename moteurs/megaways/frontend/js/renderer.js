// Affichage DOM du Megaways : rouleaux à hauteur variable, rouleau du haut, cascades.
// Toutes les images, couleurs et textes viennent du thème (theme/theme.json).

const sleep = (ms) => new Promise((res) => setTimeout(res, ms));

export class MegawaysRenderer {
  constructor(root, theme, gameData) {
    this.root = root;
    this.theme = theme;
    this.numReels = gameData.numReels;
    this.topReels = gameData.topReels;
    this.speed = 1;
    this.skip = false;
    this.sounds = {};
    this.build();
  }

  // ------------------------------------------------------------------ outils
  wait(ms) {
    return sleep(this.skip ? Math.min(ms * 0.1, 60) : ms * this.speed);
  }
  sound(name) {
    const src = this.theme.sounds?.[name];
    if (!src) return;
    const a = (this.sounds[name] ||= new Audio(`theme/${src}`));
    a.currentTime = 0;
    a.play().catch(() => {});
  }
  img(sym) {
    const s = this.theme.symbols[sym];
    return s ? `theme/${s.image}` : "";
  }
  cellEl(sym) {
    const el = document.createElement("div");
    el.className = `cell sym-${sym}`;
    el.dataset.sym = sym;
    const i = document.createElement("img");
    i.src = this.img(sym);
    i.alt = this.theme.symbols[sym]?.name ?? sym;
    i.draggable = false;
    el.appendChild(i);
    return el;
  }

  // ------------------------------------------------------------------ structure
  build() {
    this.root.innerHTML = `
      <div class="mw-info">
        <div class="mw-ways"><span class="n">0</span> ${this.theme.texts.ways}</div>
        <div class="mw-fs hidden"></div>
        <div class="mw-mult hidden">x1</div>
      </div>
      <div class="mw-frame">
        <div class="mw-top"></div>
        <div class="mw-reels"></div>
        <div class="mw-winlabel hidden"></div>
      </div>
      <div class="mw-banner hidden"><div class="t"></div><div class="v"></div></div>`;
    this.waysEl = this.root.querySelector(".mw-ways .n");
    this.fsEl = this.root.querySelector(".mw-fs");
    this.multEl = this.root.querySelector(".mw-mult");
    this.topEl = this.root.querySelector(".mw-top");
    this.reelsEl = this.root.querySelector(".mw-reels");
    this.winLabel = this.root.querySelector(".mw-winlabel");
    this.bannerEl = this.root.querySelector(".mw-banner");
    this.reelEls = [];
    for (let r = 0; r < this.numReels; r++) {
      const el = document.createElement("div");
      el.className = "reel";
      this.reelsEl.appendChild(el);
      this.reelEls.push(el);
    }
    // le rouleau du haut couvre les rouleaux topReels (positions en % de la largeur)
    if (this.topReels.length) {
      const w = 100 / this.numReels;
      this.topEl.style.left = `${this.topReels[0] * w}%`;
      this.topEl.style.width = `${this.topReels.length * w}%`;
    } else {
      this.topEl.style.display = "none";
      this.root.querySelector(".mw-frame").classList.add("no-top");
    }
    this.cols = Array.from({ length: this.numReels }, () => []);
    this.top = [];
    this.root.addEventListener("pointerdown", () => (this.skip = true));
  }

  reset() {
    this.skip = false;
    this.winLabel.classList.add("hidden");
  }

  setMode(mode) {
    document.body.classList.toggle("freegame", mode === "freegame");
    if (mode === "basegame") {
      this.fsEl.classList.add("hidden");
      this.multEl.classList.add("hidden");
    }
  }

  // position d'une case dans sa colonne (en %)
  place(el, row, h) {
    el.style.top = `${(row * 100) / h}%`;
    el.style.height = `${100 / h}%`;
  }
  placeTop(el, i) {
    const n = this.topReels.length;
    el.style.left = `${(i * 100) / n}%`;
    el.style.width = `${100 / n}%`;
  }

  // ------------------------------------------------------------------ tirage
  async reveal(board, top, ways, anticipation) {
    this.sound("spin");
    this.clearMarks();
    // les anciens symboles tombent
    for (const col of this.cols) for (const c of col) c.el.classList.add("leave");
    for (const c of this.top) c.el.classList.add("leave");
    await this.wait(180);
    this.reelEls.forEach((el) => (el.innerHTML = ""));
    this.topEl.innerHTML = "";
    this.cols = board.map(() => []);
    this.top = [];
    this.waysEl.textContent = ways.toLocaleString("fr-FR");

    if (top) {
      top.forEach((sym, i) => {
        const el = this.cellEl(sym);
        el.classList.add("enter-side");
        this.placeTop(el, i + top.length);
        this.topEl.appendChild(el);
        this.top.push({ sym, el });
      });
    }
    board.forEach((col, r) => {
      const h = col.length;
      col.forEach((sym, row) => {
        const el = this.cellEl(sym);
        this.place(el, row - h - 1, h);
        this.reelEls[r].appendChild(el);
        this.cols[r].push({ sym, el });
      });
    });
    this.reelsEl.offsetHeight; // reflow avant animation

    if (top) this.top.forEach((c, i) => this.placeTop(c.el, i));
    for (let r = 0; r < board.length; r++) {
      if (anticipation[r]) {
        this.reelEls[r].classList.add("anticipation");
        await this.wait(650);
      }
      const h = board[r].length;
      this.cols[r].forEach((c, row) => this.place(c.el, row, h));
      this.sound("stop");
      await this.wait(110);
      this.reelEls[r].classList.remove("anticipation");
    }
    await this.wait(280);
  }

  // ------------------------------------------------------------------ gains
  find(pos) {
    const [r, row] = pos;
    if (row === -1) return this.top[this.topReels.indexOf(r)]?.el;
    return this.cols[r]?.[row]?.el;
  }
  clearMarks() {
    this.root.querySelectorAll(".cell.win, .cell.dim").forEach((e) => e.classList.remove("win", "dim"));
  }

  async showWins(wins, total, mult) {
    this.sound(total >= 1000 ? "bigWin" : "win");
    const hit = new Set();
    for (const w of wins) for (const p of w.positions) hit.add(this.find(p));
    this.root.querySelectorAll(".cell").forEach((el) => el.classList.toggle("dim", !hit.has(el)));
    hit.forEach((el) => el && el.classList.add("win"));
    const lines = wins
      .map((w) => `<span><img src="${this.img(w.symbol)}"> ×${w.kind} · ${w.ways.toLocaleString("fr-FR")} ${this.theme.texts.ways.toLowerCase()}</span>`)
      .join("");
    const m = mult > 1 ? ` <b class="x">x${mult}</b>` : "";
    this.winLabel.innerHTML = `<div class="amt">${this.money(total)}${m}</div><div class="lines">${lines}</div>`;
    this.winLabel.classList.remove("hidden");
    await this.wait(1000);
  }

  async highlight(positions) {
    this.sound("scatter");
    this.clearMarks();
    positions.forEach((p) => this.find(p)?.classList.add("win"));
    await this.wait(900);
    this.clearMarks();
  }

  // ------------------------------------------------------------------ cascade
  async tumble(e) {
    this.sound("tumble");
    const gone = new Set(e.explode.map((p) => this.find(p)));
    gone.forEach((el) => el && el.classList.add("explode"));
    await this.wait(380);
    this.winLabel.classList.add("hidden");
    this.clearMarks();

    for (let r = 0; r < this.cols.length; r++) {
      const keep = this.cols[r].filter((c) => !gone.has(c.el));
      this.cols[r].filter((c) => gone.has(c.el)).forEach((c) => c.el.remove());
      const fresh = (e.newSymbols[r] || []).map((sym) => ({ sym, el: this.cellEl(sym) }));
      const h = this.cols[r].length;
      fresh.forEach((c, i) => {
        this.place(c.el, i - fresh.length - 1, h);
        this.reelEls[r].appendChild(c.el);
      });
      this.cols[r] = [...fresh, ...keep];
    }
    if (this.top.length) {
      const keep = this.top.filter((c) => !gone.has(c.el));
      this.top.filter((c) => gone.has(c.el)).forEach((c) => c.el.remove());
      const fresh = (e.newTop || []).map((sym) => ({ sym, el: this.cellEl(sym) }));
      fresh.forEach((c, i) => {
        this.placeTop(c.el, keep.length + fresh.length + i);
        this.topEl.appendChild(c.el);
      });
      this.top = [...keep, ...fresh];
    }
    this.reelsEl.offsetHeight;
    this.cols.forEach((col) => col.forEach((c, row) => this.place(c.el, row, col.length)));
    this.top.forEach((c, i) => this.placeTop(c.el, i));
    this.waysEl.textContent = e.ways.toLocaleString("fr-FR");
    await this.wait(420);
  }

  // ------------------------------------------------------------------ free spins
  async multiplier(value, silent = false) {
    this.multEl.textContent = `x${value}`;
    this.multEl.classList.remove("hidden");
    if (silent) return;
    this.sound("multiplier");
    this.multEl.classList.remove("pop");
    void this.multEl.offsetWidth;
    this.multEl.classList.add("pop");
    await this.wait(250);
  }

  freeSpins(n, total) {
    this.fsEl.textContent = `${this.theme.texts.freeSpins} ${n} / ${total}`;
    this.fsEl.classList.remove("hidden");
  }

  async banner(kind, value) {
    const t = this.theme.texts;
    const map = {
      freeSpins: [t.freeSpins, `${value}`],
      retrigger: [`+ ${t.freeSpins}`, `${value}`],
      totalWin: [t.totalWin, this.money(value)],
      maxWin: [t.maxWin, this.money(value)],
    };
    const [title, v] = map[kind];
    if (kind === "freeSpins") this.sound("freeSpins");
    this.bannerEl.querySelector(".t").textContent = title;
    this.bannerEl.querySelector(".v").textContent = v;
    this.bannerEl.className = `mw-banner ${kind}`;
    const skipWas = this.skip;
    this.skip = false;
    await Promise.race([sleep(2200 * this.speed), new Promise((res) => this.bannerEl.addEventListener("pointerdown", res, { once: true }))]);
    this.skip = skipWas;
    this.bannerEl.classList.add("hidden");
  }

  // montant en x mise (centièmes) -> texte en devise ; fourni par main.js
  money(amount) {
    return String(amount / 100);
  }
}
