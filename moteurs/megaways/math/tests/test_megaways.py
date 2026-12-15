"""Tests du moteur Megaways (sans le Math SDK) :  python -m pytest tests"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import game_settings as gs  # noqa: E402
from megaways import Board, MegawaysEngine  # noqa: E402
from round import play_round, round_tenth  # noqa: E402

PAY = {(3, "A"): 1.0, (4, "A"): 2.0, (5, "A"): 4.0, (6, "A"): 8.0, (3, "B"): 0.5}
ENG = MegawaysEngine(PAY, top_reels=[1, 2, 3, 4])


def board(reels, top=None):
    strips = [["X", "Y", "Z"] * 4 for _ in reels]
    return Board([list(r) for r in reels], top, [0] * len(reels), 0, strips, ["X", "Y", "Z", "Q"] * 3)


def test_ways_count_includes_top_reel():
    b = board([["A", "B"], ["C", "C", "C"], ["C"] * 4, ["C"] * 5, ["C"] * 6, ["C"] * 7], ["C"] * 4)
    assert ENG.total_ways(b) == 2 * 4 * 5 * 6 * 7 * 7


def test_simple_ways_win():
    # A sur 3 rouleaux : 2 x 1 x 3 = 6 ways à 1.0
    b = board([["A", "A", "B"], ["A", "C"], ["A", "A", "A"], ["C", "C"], ["C"], ["C"]], ["C"] * 4)
    total, wins = ENG.evaluate(b)
    assert total == 6.0
    assert wins[0]["ways"] == 6 and wins[0]["kind"] == 3


def test_wild_on_top_reel_substitutes():
    b = board([["A"], ["C"], ["A"], ["C"], ["C"], ["C"]], ["W", "C", "C", "C"])
    total, wins = ENG.evaluate(b)
    assert total == 1.0 and [1, -1] in wins[0]["positions"]


def test_multiplier_applies():
    b = board([["A"], ["A"], ["A"], ["C"], ["C"], ["C"]], ["C"] * 4)
    assert ENG.evaluate(b, 5)[0] == 5.0


def test_tumble_keeps_heights_and_refills():
    b = board([["A", "C"], ["A"], ["A", "C", "C"], ["C"], ["C"], ["C"]], ["A", "C", "C", "C"])
    _, wins = ENG.evaluate(b)
    before = b.heights
    detail = ENG.tumble(b, wins)
    assert b.heights == before
    assert b.reels[0][1] == "C"                       # le C restant est tombé en bas
    assert len(detail["newSymbols"][0]) == 1
    assert len(b.top) == 4 and b.top[:3] == ["C", "C", "C"]   # le haut glisse vers la gauche
    assert detail["newTop"] == [b.top[3]]


def test_round_tenth():
    assert round_tenth(0) == 0 and round_tenth(0.02) == 0.1 and round_tenth(1.26) == 1.3


def test_rounds_are_consistent():
    rng = random.Random(5)
    for i in range(400):
        r = play_round(rng, force_scatters=4 if i % 40 == 0 else 0)
        ev = r["events"]
        assert [e["index"] for e in ev] == list(range(len(ev)))
        steps = sum(e["totalWin"] for e in ev if e["type"] == "winInfo")
        assert steps == round(r["win"] * 100)
        assert all(e["totalWin"] % 10 == 0 for e in ev if e["type"] == "winInfo")   # multiples de 0,1 x
        for e in ev:
            if e["type"] == "winInfo":
                assert sum(w["win"] for w in e["wins"]) == e["totalWin"]
        assert r["win"] <= gs.WINCAP
        if i % 40 == 0:
            assert r["triggered"] and any(e["type"] == "freeSpinEnd" for e in ev)


def test_freegame_multiplier_never_resets():
    rng = random.Random(9)
    r = play_round(rng, force_scatters=6)
    mults = [e["globalMult"] for e in r["events"] if e["type"] == "updateGlobalMult"]
    assert mults == sorted(mults) and len(mults) > 0
