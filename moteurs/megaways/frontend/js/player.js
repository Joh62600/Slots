// Lit les événements d'un book, dans l'ordre, et appelle le renderer pour chacun.
// Le renderer ne connaît pas les maths, le player ne connaît pas les graphismes :
// pour un autre habillage, on garde ce fichier et on change le renderer ou le thème.

export class BookPlayer {
  constructor(renderer, hud) {
    this.r = renderer;
    this.hud = hud;
  }

  async play(events) {
    this.r.reset();
    for (const e of events) {
      const fn = this.handlers[e.type];
      if (fn) await fn.call(this, e);
    }
  }

  handlers = {
    async reveal(e) {
      if (e.gameType === "freegame") this.r.setMode("freegame");
      await this.r.reveal(e.board, e.top, e.ways, e.anticipation || []);
    },
    async winInfo(e) {
      await this.r.showWins(e.wins, e.totalWin, e.multiplier);
    },
    async updateTumbleWin(e) {
      this.hud.tumbleWin(e.amount);
    },
    async tumbleBoard(e) {
      await this.r.tumble(e);
    },
    async updateGlobalMult(e) {
      await this.r.multiplier(e.globalMult);
    },
    async setWin(e) {
      this.hud.spinWin(e.amount);
    },
    async setTotalWin(e) {
      this.hud.totalWin(e.amount);
    },
    async freeSpinTrigger(e) {
      await this.r.highlight(e.positions);
      await this.r.banner("freeSpins", e.totalFs);
      this.r.setMode("freegame");
      this.r.freeSpins(0, e.totalFs);
      await this.r.multiplier(1, true);
    },
    async updateFreeSpin(e) {
      this.r.freeSpins(e.amount, e.total);
    },
    async freeSpinRetrigger(e) {
      await this.r.highlight(e.positions);
      await this.r.banner("retrigger", e.totalFs);
    },
    async freeSpinEnd(e) {
      await this.r.banner("totalWin", e.amount);
      this.r.setMode("basegame");
    },
    async wincap(e) {
      await this.r.banner("maxWin", e.amount);
    },
    async finalWin(e) {
      this.hud.totalWin(e.amount);
    },
  };
}
