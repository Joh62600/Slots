"""Prépare les fichiers du front à partir des maths.

    python tools/export_front.py                         # game-data.json seulement
    python tools/export_front.py --library <dossier library du SDK>   # + books de démo

- frontend/game-data.json : gains, free spins, prix, etc. (lu par le front pour les règles)
- frontend/demo/books_*.json : un échantillon de books du SDK, pour jouer sans RGS
"""
import argparse
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import game_settings as gs  # noqa: E402
from round import ENGINE, strips  # noqa: E402

FRONT = os.path.join(os.path.dirname(HERE), "frontend")


def game_data():
    main, top = strips("BR0")
    rng = random.Random(4)
    while True:  # un premier plateau joli et sans gain
        b = ENGINE.spin(rng, main, gs.HEIGHTS["basegame"], top)
        if not ENGINE.evaluate(b)[1] and not ENGINE.scatter_positions(b):
            break
    max_ways = 1
    for r in range(gs.NUM_REELS):
        max_ways *= max(gs.HEIGHTS["basegame"][r]) + (1 if r in gs.TOP_REELS else 0)
    all_h = [h for reel in gs.HEIGHTS["basegame"] for h in reel]
    return {
        "gameId": gs.GAME_ID,
        "numReels": gs.NUM_REELS,
        "topReels": gs.TOP_REELS,
        "minRows": min(all_h),
        "maxRows": gs.MAX_ROWS,
        "maxWays": max_ways,
        "wild": gs.WILD,
        "scatter": gs.SCATTER,
        "pays": {s: {str(k + gs.MIN_KIND): v for k, v in enumerate(p)} for s, p in gs.PAYS.items()},
        "fsTrigger": gs.FS_TRIGGER,
        "fsRetrigger": gs.FS_RETRIGGER,
        "multiplier": gs.MULTIPLIER,
        "wincap": gs.WINCAP,
        "rtp": gs.RTP,
        "modes": {"base": {"cost": 1}, "bonus": {"cost": gs.BONUS_BUY_COST}},
        "idleBoard": {"board": b.reels, "top": b.top, "ways": ENGINE.total_ways(b)},
    }


def stream_books(path):
    """Lit les books un par un (les fichiers font des centaines de Mo une fois décompressés)."""
    import io
    import zstandard
    with open(path, "rb") as f:
        for line in io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(f), encoding="utf-8"):
            if line.strip():
                yield json.loads(line)


def sample(path, n_plain, n_fs, rng):
    """Échantillon au hasard : n_plain books sans free spins, n_fs avec, plus un gain max s'il y en a."""
    plain, fs, cap = [], [], []
    seen_plain = seen_fs = 0
    for b in stream_books(path):
        item = {"payoutMultiplier": b["payoutMultiplier"], "events": b["events"]}
        if b["payoutMultiplier"] >= gs.WINCAP * 100 and not cap:
            cap.append(item)
            continue
        if any(e["type"] == "freeSpinTrigger" for e in b["events"]):
            seen_fs += 1
            bucket, size, seen = fs, n_fs, seen_fs
        else:
            seen_plain += 1
            bucket, size, seen = plain, n_plain, seen_plain
        if len(bucket) < size:
            bucket.append(item)
        else:  # échantillonnage réservoir
            k = rng.randrange(seen)
            if k < size:
                bucket[k] = item
    out = plain + fs + cap
    rng.shuffle(out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--library")
    a = ap.parse_args()
    with open(os.path.join(FRONT, "game-data.json"), "w", encoding="utf-8") as f:
        json.dump(game_data(), f, ensure_ascii=False, indent=1)
    print("écrit frontend/game-data.json")
    if a.library:
        rng = random.Random(1)
        os.makedirs(os.path.join(FRONT, "demo"), exist_ok=True)
        pub = os.path.join(a.library, "publish_files")
        for mode, n_plain, n_fs in (("base", 180, 6), ("bonus", 0, 14)):
            s = sample(os.path.join(pub, f"books_{mode}.jsonl.zst"), n_plain, n_fs, rng)
            with open(os.path.join(FRONT, "demo", f"books_{mode}.json"), "w") as f:
                json.dump(s, f, separators=(",", ":"))
            print(f"écrit demo/books_{mode}.json ({len(s)} books)")


if __name__ == "__main__":
    main()
