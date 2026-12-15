// Connexion au RGS de Stake Engine, ou mode démo (books d'exemple) si l'URL n'a pas de sessionID.
// Montants RGS : entiers à 6 décimales (1 000 000 = 1,00).

export const MONEY = 1_000_000;

function eventsOf(round) {
  if (!round) return [];
  const s = round.state ?? round.events ?? round;
  if (Array.isArray(s)) return s;
  if (s && Array.isArray(s.events)) return s.events;
  return [];
}

export class RgsClient {
  constructor(params) {
    this.sessionID = params.get("sessionID");
    this.base = params.get("rgs_url");
    if (this.base && !/^https?:\/\//.test(this.base)) this.base = "https://" + this.base;
    this.demo = false;
  }

  async post(path, body) {
    const r = await fetch(`${this.base}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sessionID: this.sessionID, ...body }),
    });
    const data = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(data.message || data.code || `RGS ${r.status}`);
    return data;
  }

  async authenticate() {
    const d = await this.post("/wallet/authenticate", {});
    return {
      balance: d.balance.amount,
      currency: d.balance.currency,
      config: d.config,
      // partie en cours à reprendre (connexion coupée pendant un tour)
      activeRound: d.round && d.round.active ? { events: eventsOf(d.round), payoutMultiplier: d.round.payoutMultiplier } : null,
    };
  }

  async play(amount, mode) {
    const d = await this.post("/wallet/play", { amount, mode: mode.toUpperCase() });
    return { balance: d.balance.amount, events: eventsOf(d.round), payoutMultiplier: d.round.payoutMultiplier };
  }

  async endRound() {
    const d = await this.post("/wallet/end-round", {});
    return { balance: d.balance.amount };
  }
}

// Mode démo : tire un book au hasard parmi les exemples générés par le Math SDK (demo/*.json).
export class DemoClient {
  constructor(gameData) {
    this.demo = true;
    this.books = {};
    this.gameData = gameData;
    this.balance = 1000 * MONEY;
    this.pending = 0;
  }

  async load(mode) {
    if (!this.books[mode]) {
      const r = await fetch(`demo/books_${mode}.json`);
      this.books[mode] = await r.json();
    }
    return this.books[mode];
  }

  async authenticate() {
    const levels = [0.1, 0.2, 0.4, 0.6, 0.8, 1, 2, 4, 6, 8, 10, 20, 50, 100].map((x) => x * MONEY);
    return {
      balance: this.balance,
      currency: "EUR",
      config: { minBet: levels[0], maxBet: levels.at(-1), stepBet: 0.1 * MONEY, defaultBetLevel: MONEY, betLevels: levels },
      activeRound: null,
    };
  }

  async play(amount, mode) {
    if (amount > this.balance) throw new Error("Solde insuffisant");
    const books = await this.load(mode);
    const book = books[Math.floor(Math.random() * books.length)];
    this.balance -= amount;
    const cost = this.gameData.modes[mode]?.cost ?? 1;
    this.pending = Math.round((amount / cost) * (book.payoutMultiplier / 100));
    return { balance: this.balance, events: book.events, payoutMultiplier: book.payoutMultiplier };
  }

  async endRound() {
    this.balance += this.pending;
    this.pending = 0;
    return { balance: this.balance };
  }
}
