// Point d'entrée : charge le thème et les données du jeu, branche le RGS (ou la démo) et l'interface.

import { RgsClient, DemoClient, MONEY } from "./rgs.js";
import { MegawaysRenderer } from "./renderer.js";
import { BookPlayer } from "./player.js";

const $ = (s) => document.querySelector(s);
const params = new URLSearchParams(location.search);

async function json(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url} : ${r.status}`);
  return r.json();
}

function applyTheme(theme) {
  const root = document.documentElement.style;
  for (const [k, v] of Object.entries(theme.colors)) root.setProperty(`--${k}`, v);
  root.setProperty("--font", theme.font);
  if (theme.background.basegame) root.setProperty("--bg-image", `url("theme/${theme.background.basegame}")`);
  if (theme.background.freegame) root.setProperty("--bg-image-free", `url("theme/${theme.background.freegame}")`);
  document.title = theme.title;
  $("#logo").innerHTML = theme.logo ? `<img src="theme/${theme.logo}" alt="${theme.title}">` : theme.title;
  for (const el of document.querySelectorAll("[data-text]")) el.textContent = theme.texts[el.dataset.text] ?? el.textContent;
  // précharge les symboles pour éviter un clignotement au premier tour
  for (const s of Object.values(theme.symbols)) new Image().src = `theme/${s.image}`;
}

function formatter(currency, decimals) {
  try {
    const f = new Intl.NumberFormat(params.get("lang") || "fr-FR", { style: "currency", currency, minimumFractionDigits: decimals });
    return (v) => f.format(v);
  } catch {
    return (v) => `${v.toFixed(decimals)} ${currency}`; // monnaies sociales (pas un code ISO)
  }
}

async function main() {
  const [theme, gameData] = await Promise.all([json("theme/theme.json"), json("game-data.json")]);
  applyTheme(theme);

  const client = params.get("sessionID") ? new RgsClient(params) : new DemoClient(gameData);
  if (client.demo) $("#demo").classList.remove("hidden");
  const auth = await client.authenticate();
  const fmt = formatter(auth.currency, theme.currencyDecimals);

  const levels = auth.config.betLevels?.length ? auth.config.betLevels : [auth.config.minBet];
  let betIndex = Math.max(0, levels.indexOf(auth.config.defaultBetLevel));
  let balance = auth.balance;
  let busy = false;
  let auto = 0;

  const renderer = new MegawaysRenderer($("#game"), theme, gameData);
  const bet = () => levels[betIndex];
  // montants du book : centièmes de la mise de base
  const fromBook = (a) => fmt(((bet() / MONEY) * a) / 100);
  renderer.money = fromBook;

  const hud = {
    balance: () => ($("#balance").textContent = fmt(balance / MONEY)),
    bet: () => {
      $("#bet").textContent = fmt(bet() / MONEY);
      $("#buy-price").textContent = fmt((bet() * gameData.modes.bonus.cost) / MONEY);
    },
    win: (a) => ($("#win").textContent = a ? fromBook(a) : "—"),
    tumbleWin: (a) => hud.win(a),
    spinWin: () => {},
    totalWin: (a) => hud.win(a),
  };
  hud.balance();
  hud.bet();
  hud.win(0);
  const player = new BookPlayer(renderer, hud);

  // premier plateau, sans gain
  await renderer.reveal(gameData.idleBoard.board, gameData.idleBoard.top, gameData.idleBoard.ways, []);

  function lock(v) {
    busy = v;
    for (const b of document.querySelectorAll(".lockable")) b.disabled = v;
  }

  async function playRound(mode) {
    if (busy) return;
    const cost = bet() * (gameData.modes[mode]?.cost ?? 1);
    if (cost > balance) {
      toast("Solde insuffisant");
      auto = 0;
      return;
    }
    lock(true);
    hud.win(0);
    try {
      const res = await client.play(cost, mode);
      balance = res.balance;
      hud.balance();
      await player.play(res.events);
      const end = await client.endRound();
      balance = end.balance;
      hud.balance();
    } catch (err) {
      toast(err.message);
      auto = 0;
    } finally {
      lock(false);
    }
    if (auto > 0 && mode === "base") {
      auto--;
      $("#auto").textContent = auto ? `AUTO ${auto}` : "AUTO";
      setTimeout(() => playRound("base"), 250);
    }
  }

  // reprise d'une partie interrompue
  if (auth.activeRound) {
    lock(true);
    await player.play(auth.activeRound.events);
    balance = (await client.endRound()).balance;
    hud.balance();
    lock(false);
  }

  $("#spin").onclick = () => playRound("base");
  $("#bet-minus").onclick = () => { if (!busy && betIndex > 0) { betIndex--; hud.bet(); } };
  $("#bet-plus").onclick = () => { if (!busy && betIndex < levels.length - 1) { betIndex++; hud.bet(); } };
  $("#turbo").onclick = (e) => {
    const on = e.currentTarget.classList.toggle("on");
    renderer.speed = on ? theme.speed.turbo : theme.speed.normal;
  };
  $("#auto").onclick = (e) => {
    if (auto) { auto = 0; e.currentTarget.textContent = "AUTO"; return; }
    auto = 25;
    e.currentTarget.textContent = `AUTO ${auto}`;
    playRound("base");
  };
  $("#buy").onclick = () => !busy && $("#buy-modal").classList.remove("hidden");
  $("#buy-cancel").onclick = () => $("#buy-modal").classList.add("hidden");
  $("#buy-ok").onclick = () => { $("#buy-modal").classList.add("hidden"); playRound("bonus"); };
  $("#info").onclick = () => { $("#rules").innerHTML = rules(theme, gameData); $("#info-modal").classList.remove("hidden"); };
  $("#info-close").onclick = () => $("#info-modal").classList.add("hidden");
  document.addEventListener("keydown", (e) => {
    if (e.code === "Space" && !e.repeat && document.activeElement.tagName !== "INPUT") { e.preventDefault(); playRound("base"); }
  });
}

function rules(theme, d) {
  const sym = (s) => `<img class="r-sym" src="theme/${theme.symbols[s].image}" alt="${theme.symbols[s].name}">`;
  const kinds = Object.keys(Object.values(d.pays)[0]);
  const rows = Object.entries(d.pays)
    .map(([s, p]) => `<tr><td>${sym(s)}</td>${kinds.map((k) => `<td>${p[k]}×</td>`).join("")}</tr>`)
    .join("");
  const fs = Object.entries(d.fsTrigger).map(([n, v]) => `${n} ${sym(d.scatter)} = ${v}`).join(" · ");
  const re = Object.entries(d.fsRetrigger).map(([n, v]) => `${n} = +${v}`).join(" · ");
  return `
    <h3>Gains par way (× mise)</h3>
    <table><tr><th></th>${kinds.map((k) => `<th>${k}</th>`).join("")}</tr>${rows}</table>
    <p>Chaque rouleau affiche de ${d.minRows} à ${d.maxRows} symboles à chaque tour, ce qui change le nombre de façons de gagner (jusqu'à ${d.maxWays.toLocaleString("fr-FR")}).
    Un gain se forme avec le même symbole sur des rouleaux voisins à partir du rouleau de gauche. Gains par way × nombre de ways.</p>
    <p>${sym(d.wild)} remplace tous les symboles sauf ${sym(d.scatter)}. Il n'apparaît que sur le rouleau du haut.</p>
    <p><b>Cascades :</b> les symboles gagnants disparaissent et de nouveaux tombent, tant qu'il y a des gains.</p>
    <p><b>Free spins :</b> ${fs}. Pendant les free spins, le multiplicateur augmente de 1 à chaque cascade et n'est jamais remis à zéro. Relance : ${re}.</p>
    <p>Achat des free spins : ${d.modes.bonus.cost}× la mise. Gain max : ${d.wincap.toLocaleString("fr-FR")}× la mise. RTP : ${(d.rtp * 100).toLocaleString("fr-FR", { minimumFractionDigits: 2 })} %.</p>
    <p>Un dysfonctionnement annule toutes les parties et tous les paiements.</p>`;
}

function toast(msg) {
  const t = document.querySelector("#toast");
  t.textContent = msg;
  t.classList.remove("hidden");
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => t.classList.add("hidden"), 2500);
}

main().catch((e) => {
  console.error(e);
  toast(e.message);
});
