"""The opening repertoire practised on the Openings tab, split by line.

Edit ``REPERTOIRE`` to change what you practise. Each line is written as ordinary move text from the
starting position. ``tabiya`` is how many plies are common to every line before your own choices begin:
the stats only count positions from there on, so the start position (reached in every game) never counts.
``style`` names how the opening plays, shown as tags.
``preview`` is how many plies of the first line the opening's thumbnail shows (default: the moves every line shares).
``freq`` is the % of 1400-1800 Lichess blitz/rapid games, with your moves, that reach the line's first move no other line has.
Lines are practised most frequent first.
Lines are replayed with python-chess on import, so a typo fails loudly here and in the tests.
"""
from __future__ import annotations

import re
from functools import lru_cache

import chess

from collector.analysis import position_key

REPERTOIRE = [
    {"id": "london", "name": "London System", "colour": "white", "tabiya": 2, "preview": 3, "style": "System, Solid", "lines": [
        {"id": "london-e6", "freq": 9.8, "name": "1…e6, …Bd6 and …Bxg3",
         "moves": "1.d4 e6 2.Bf4 d5 3.e3 Bd6 4.Bg3 Bxg3 5.hxg3 Nf6 6.Nf3 Nc6 7.c3 Bd7 8.Bd3"},
        {"id": "london-d5-bf5", "freq": 6.9, "name": "Symmetrical 2…Bf5, …Bxf4",
         "moves": "1.d4 d5 2.Bf4 Bf5 3.e3 e6 4.Nf3 Bd6 5.c3 Bxf4 6.exf4 Nf6 7.Bd3 Bxd3 8.Qxd3"},
        {"id": "london-englund", "freq": 5.6, "name": "Englund Gambit 3…Qe7",
         "moves": "1.d4 e5 2.dxe5 Nc6 3.Nf3 Qe7 4.Bf4 Qb4+ 5.Bd2 Qxb2 6.Nc3 Bb4 7.Rb1 Qa3 8.Rb3"},
        {"id": "london-nf6-g6", "freq": 5, "name": "1…Nf6: King's Indian setup",
         "moves": "1.d4 Nf6 2.Bf4 g6 3.e3 Bg7 4.Nf3 O-O 5.Be2 d6 6.h3 Nbd7 7.c3 Re8 8.Nbd2"},
        {"id": "london-nf6-e6", "freq": 4.4, "name": "1…Nf6 and 2…e6",
         "moves": "1.d4 Nf6 2.Bf4 e6 3.e3 d5 4.Nf3 Bd6 5.Bg3 O-O 6.Nbd2 c5 7.c3 Nc6 8.Bd3"},
        {"id": "london-nf6-d5", "freq": 4.3, "name": "1…Nf6 and 2…d5",
         "moves": "1.d4 Nf6 2.Bf4 d5 3.e3 e6 4.Nf3 Bd6 5.Bg3 O-O 6.Nbd2 c5 7.c3 Nc6 8.Bd3"},
        {"id": "london-bd6", "freq": 3.6, "name": "…e6 and …Bd6, castling",
         "moves": "1.d4 d5 2.Bf4 Nf6 3.e3 e6 4.Nf3 Bd6 5.Bg3 O-O 6.Nbd2 c5 7.c3 Nc6 8.Bd3"},
        {"id": "london-nc6-bf5", "freq": 3.3, "name": "2…Nc6 with …Bf5 and …Bxf4",
         "moves": "1.d4 d5 2.Bf4 Nc6 3.e3 Bf5 4.Nf3 e6 5.c3 Bd6 6.Bd3 Bxf4 7.exf4 Bxd3 8.Qxd3"},
        {"id": "london-nc6", "freq": 3.2, "name": "2…Nc6 with …Bg4",
         "moves": "1.d4 d5 2.Bf4 Nc6 3.e3 Nf6 4.Nf3 Bg4 5.Be2 e6 6.c3 Bd6 7.Bd3 Bxf4 8.exf4"},
        {"id": "london-nf6-d6", "freq": 2.9, "name": "1…Nf6 and 2…d6",
         "moves": "1.d4 Nf6 2.Bf4 d6 3.e3 g6 4.Nf3 Bg7 5.c3 O-O 6.Bd3 Nbd7 7.Nbd2 Re8 8.O-O"},
        {"id": "london-c5-nf6", "freq": 2.6, "name": "Early …c5 with …Nf6 and …Qb6",
         "moves": "1.d4 d5 2.Bf4 c5 3.e3 Nc6 4.c3 Nf6 5.Nf3 Qb6 6.Qc2 Bf5 7.dxc5 Bxc2 8.cxb6"},
        {"id": "london-e6-bd6", "freq": 2.5, "name": "2…e6 and …Bd6",
         "moves": "1.d4 d5 2.Bf4 e6 3.e3 Bd6 4.Bg3 Bxg3 5.hxg3 Nf6 6.Nf3 Nc6 7.c3 Bd7 8.Bd3"},
        {"id": "london-nf6-bf5", "freq": 2.5, "name": "…Nf6 and …Bf5: the c4 push",
         "moves": "1.d4 d5 2.Bf4 Nf6 3.e3 Bf5 4.c4 e6 5.Nc3 Bb4 6.Qb3 Bxc3+ 7.bxc3 b6 8.Nf3"},
        {"id": "london-caro", "freq": 2.5, "name": "Caro-Kann setup, …c6 and …Bf5",
         "moves": "1.d4 d5 2.Bf4 c6 3.e3 Bf5 4.c4 e6 5.Nc3 Nf6 6.Qb3 Qb6 7.c5 Qxb3 8.axb3"},
        {"id": "london-e6-nf6", "freq": 2.2, "name": "2…e6 and 3…Nf6",
         "moves": "1.d4 d5 2.Bf4 e6 3.e3 Nf6 4.Nf3 Bd6 5.Bg3 O-O 6.Nbd2 c5 7.c3 Nc6 8.Bd3"},
        {"id": "london-nf6-nc6", "freq": 2, "name": "…Nf6, …Nc6 and …Bg4",
         "moves": "1.d4 d5 2.Bf4 Nf6 3.e3 Nc6 4.Nf3 Bg4 5.Be2 e6 6.c3 Bd6 7.Bd3 Bxf4 8.exf4"},
        {"id": "london-e6-c5", "freq": 1.9, "name": "2…e6 and 3…c5",
         "moves": "1.d4 d5 2.Bf4 e6 3.e3 c5 4.Nf3 Nc6 5.c3 Nf6 6.Nbd2 Bd6 7.Bg3 O-O 8.Bd3"},
    ]},
    {"id": "colle", "name": "Colle System", "colour": "white", "tabiya": 2, "preview": 5, "style": "System, Solid", "lines": [
        {"id": "colle-nf6-d5", "freq": 5, "name": "1…Nf6 2.Nf3 d5: Traditional Colle",
         "moves": "1.d4 Nf6 2.Nf3 d5 3.e3 e6 4.Bd3 c5 5.c3 Nc6 6.Nbd2 Bd6 7.O-O O-O 8.dxc5"},
        {"id": "colle-d5-bf5", "freq": 4.8, "name": "2…Bf5: the Qb5+ raid",
         "moves": "1.d4 d5 2.Nf3 Bf5 3.e3 e6 4.Bd3 Bxd3 5.Qxd3 Nf6 6.O-O Bd6 7.c3 O-O 8.Nbd2"},
        {"id": "colle-nf6-e6", "freq": 4.8, "name": "1…Nf6 2.Nf3 e6",
         "moves": "1.d4 Nf6 2.Nf3 e6 3.e3 d5 4.Bd3 c5 5.c3 Nc6 6.Nbd2 Bd6 7.O-O O-O 8.dxc5"},
        {"id": "colle-nf6-e6-b", "freq": 3.3, "name": "Main line: …Nf6, …e6, …c5",
         "moves": "1.d4 d5 2.Nf3 Nf6 3.e3 e6 4.Bd3 c5 5.c3 Nc6 6.Nbd2 Bd6 7.O-O O-O 8.dxc5"},
        {"id": "colle-g6-oo", "freq": 3.1, "name": "King's Indian setup, …O-O first",
         "moves": "1.d4 Nf6 2.Nf3 g6 3.e3 Bg7 4.Bd3 O-O 5.c3 d6 6.Nbd2 Nbd7 7.O-O e5 8.e4"},
        {"id": "colle-d5-c6", "freq": 3, "name": "2…c6 with …Bg4",
         "moves": "1.d4 d5 2.Nf3 c6 3.e3 Nf6 4.Bd3 Bg4 5.c3 e6 6.Nbd2 Bd6 7.O-O Nbd7 8.Qc2"},
        {"id": "colle-e6-nf6", "freq": 2.9, "name": "2…e6 and 3…Nf6",
         "moves": "1.d4 d5 2.Nf3 e6 3.e3 Nf6 4.Bd3 c5 5.c3 Nc6 6.Nbd2 Bd6 7.O-O O-O 8.dxc5"},
        {"id": "colle-d5-bg4", "freq": 2.8, "name": "2…Bg4: Ne5 and c4",
         "moves": "1.d4 d5 2.Nf3 Bg4 3.Ne5 Bf5 4.c4 e6 5.Nc3 Bb4 6.Qa4+ Nc6 7.Nxc6 Bxc3+ 8.bxc3"},
        {"id": "colle-nc6-bg4", "freq": 2.6, "name": "2…Nc6 with …Bg4 and …e5",
         "moves": "1.d4 d5 2.Nf3 Nc6 3.e3 Bg4 4.c3 e5 5.dxe5 Nxe5 6.Nbd2 Nf6 7.Qa4+ c6 8.Nxe5"},
        {"id": "colle-d5-c5", "freq": 2.6, "name": "2…c5 with …Nc6 and …Bg4",
         "moves": "1.d4 d5 2.Nf3 c5 3.e3 Nc6 4.Bd3 Bg4 5.c3 e6 6.Nbd2 Nf6 7.O-O Bd6 8.h3"},
        {"id": "colle-nc6-nf6", "freq": 2.6, "name": "2…Nc6 and 3…Nf6",
         "moves": "1.d4 d5 2.Nf3 Nc6 3.e3 Nf6 4.c3 Bg4 5.Nbd2 e6 6.Qa4 Bd6 7.Ne5 Bxe5 8.dxe5"},
        {"id": "colle-nf6-bg4", "freq": 2.5, "name": "…Nf6 and 3…Bg4",
         "moves": "1.d4 d5 2.Nf3 Nf6 3.e3 Bg4 4.Nbd2 e6 5.Bd3 c5 6.c3 Nc6 7.O-O Bd6 8.h3"},
        {"id": "colle-e6-c5", "freq": 2.2, "name": "2…e6 and 3…c5",
         "moves": "1.d4 d5 2.Nf3 e6 3.e3 c5 4.Bd3 Nc6 5.c3 Nf6 6.Nbd2 Bd6 7.O-O O-O 8.dxc5"},
        {"id": "colle-nf6-bf5", "freq": 2, "name": "Anti-Colle 3…Bf5",
         "moves": "1.d4 d5 2.Nf3 Nf6 3.e3 Bf5 4.Bd3 Bxd3 5.Qxd3 e6 6.O-O Bd6 7.c3 O-O 8.Nbd2"},
        {"id": "colle-nc6-bf5", "freq": 1.9, "name": "2…Nc6 and 3…Bf5",
         "moves": "1.d4 d5 2.Nf3 Nc6 3.e3 Bf5 4.Bd3 Bxd3 5.Qxd3 Nf6 6.c3 e6 7.Nbd2 Bd6 8.O-O"},
        {"id": "colle-nf6-nc6", "freq": 1.9, "name": "…Nf6 and 3…Nc6",
         "moves": "1.d4 d5 2.Nf3 Nf6 3.e3 Nc6 4.c3 Bg4 5.Nbd2 e6 6.Qa4 Bd6 7.Ne5 Bxe5 8.dxe5"},
        {"id": "colle-g6-d6", "freq": 1.5, "name": "King's Indian setup, …d6 first",
         "moves": "1.d4 Nf6 2.Nf3 g6 3.e3 Bg7 4.Bd3 d6 5.c3 O-O 6.Nbd2 Nbd7 7.O-O e5 8.e4"},
        {"id": "colle-nf6-d6", "freq": 1.3, "name": "1…Nf6 and 2…d6",
         "moves": "1.d4 Nf6 2.Nf3 d6 3.e3 g6 4.Bd3 Bg7 5.c3 O-O 6.Nbd2 Nbd7 7.O-O e5 8.e4"},
    ]},
    {"id": "vienna-gambit", "name": "Vienna Gambit", "colour": "white", "tabiya": 2, "preview": 5, "style": "Gambit, Sharp", "lines": [
        {"id": "gambit-qe7", "freq": 1.5, "name": "Accepted: 4…Qe7",
         "moves": "1.e4 e5 2.Nc3 Nf6 3.f4 exf4 4.e5 Qe7 5.Qe2 Ng8 6.d4 d6 7.Nd5 Qd7 8.Nxc7+"},
        {"id": "vienna-gambit-ng8-d6", "freq": 1.1, "name": "Accepted: 4…Ng8 and …d6",
         "moves": "1.e4 e5 2.Nc3 Nf6 3.f4 exf4 4.e5 Ng8 5.Nf3 d6 6.d4 dxe5 7.Qe2 Nc6 8.Bxf4"},
        {"id": "gambit-d6", "freq": 1, "name": "Declined: 3…d6",
         "moves": "1.e4 e5 2.Nc3 Nf6 3.f4 d6 4.Nf3 Nc6 5.Bb5 Bd7 6.d3 Be7 7.Bxc6 Bxc6 8.fxe5"},
        {"id": "gambit-d6-bg4", "freq": 0.95, "name": "Declined: 3…d6 and 4…Bg4",
         "moves": "1.e4 e5 2.Nc3 Nf6 3.f4 d6 4.Nf3 Bg4 5.h3 Bxf3 6.Qxf3 Nc6 7.Bb5 Be7 8.d3"},
        {"id": "gambit-nc6-back", "freq": 0.85, "name": "Declined: 3…Nc6, knight back to c6",
         "moves": "1.e4 e5 2.Nc3 Nf6 3.f4 Nc6 4.fxe5 Nxe5 5.d4 Nc6 6.e5 Ng8 7.Nf3 Bb4 8.d5"},
        {"id": "gambit-declined-nc6", "freq": 0.72, "name": "Declined: 3…Nc6 4.fxe5",
         "moves": "1.e4 e5 2.Nc3 Nf6 3.f4 Nc6 4.fxe5 Nxe5 5.d4 Ng6 6.e5 Ng8 7.Nf3 d6 8.Bc4"},
        {"id": "gambit-d5-bg4", "freq": 0.51, "name": "Declined: 3…d5 and 5…Bg4",
         "moves": "1.e4 e5 2.Nc3 Nf6 3.f4 d5 4.fxe5 Nxe4 5.Nf3 Bg4 6.Qe2 Nxc3 7.dxc3 Bc5 8.Bf4"},
        {"id": "gambit-d5-nxc3", "freq": 0.46, "name": "Declined: 3…d5 and 5…Nxc3",
         "moves": "1.e4 e5 2.Nc3 Nf6 3.f4 d5 4.fxe5 Nxe4 5.Nf3 Nxc3 6.dxc3 Bg4 7.Be2 Bc5 8.Nd4"},
        {"id": "vienna-gambit-ng8-nc6", "freq": 0.46, "name": "Accepted: 4…Ng8 and …Nc6",
         "moves": "1.e4 e5 2.Nc3 Nf6 3.f4 exf4 4.e5 Ng8 5.Nf3 Nc6 6.d4 d6 7.Bxf4 dxe5 8.Nxe5"},
    ]},
    {"id": "vienna", "name": "Vienna Game", "colour": "white", "tabiya": 2, "style": "Attacking", "lines": [
        {"id": "vienna-bc5-qf6", "freq": 2.2, "name": "Qg4 vs 3…Bc5: the …Qf6 counter",
         "moves": "1.e4 e5 2.Nc3 Nc6 3.Bc4 Bc5 4.Qg4 Qf6 5.Nd5 Qxf2+ 6.Kd1 d6 7.Qxg7 Be6 8.Nxc7+"},
        {"id": "vienna-bc5", "freq": 1.8, "name": "2…Bc5: Nf3 and d4",
         "moves": "1.e4 e5 2.Nc3 Bc5 3.Nf3 d6 4.d4 exd4 5.Nxd4 Nf6 6.Be2 O-O 7.O-O Re8 8.Bf3"},
        {"id": "vienna-nf6-bb4", "freq": 1.5, "name": "3…Nf6 4.d3 Bb4",
         "moves": "1.e4 e5 2.Nc3 Nc6 3.Bc4 Nf6 4.d3 Bb4 5.Ne2 O-O 6.O-O d6 7.Bg5 h6 8.Bxf6"},
        {"id": "vienna-nc6", "freq": 1.5, "name": "3…Nf6 4.d3 Bc5 5.f4",
         "moves": "1.e4 e5 2.Nc3 Nc6 3.Bc4 Nf6 4.d3 Bc5 5.f4 d6 6.Nf3 Bg4 7.Na4 Nd4 8.Nxc5"},
        {"id": "vienna-nc6-d6", "freq": 1.4, "name": "2…Nc6 and 3…d6",
         "moves": "1.e4 e5 2.Nc3 Nc6 3.Bc4 d6 4.d3 Nf6 5.f4 exf4 6.Bxf4 Be7 7.Nf3 O-O 8.O-O"},
        {"id": "vienna-d6-nf6", "freq": 1.3, "name": "2…d6 and 3…Nf6",
         "moves": "1.e4 e5 2.Nc3 d6 3.Bc4 Nf6 4.d3 Be7 5.f4 exf4 6.Bxf4 O-O 7.Nf3 Nc6 8.O-O"},
        {"id": "vienna-bc5-g6", "freq": 1.2, "name": "Qg4 vs 3…Bc5: …g6",
         "moves": "1.e4 e5 2.Nc3 Nc6 3.Bc4 Bc5 4.Qg4 g6 5.Qf3 Nf6 6.Nge2 O-O 7.d3 d6 8.Bg5"},
        {"id": "vienna-nf6-h6", "freq": 0.91, "name": "3…Nf6 4.d3 h6",
         "moves": "1.e4 e5 2.Nc3 Nc6 3.Bc4 Nf6 4.d3 h6 5.f4 d6 6.Nf3 Bg4 7.h3 Bxf3 8.Qxf3"},
        {"id": "vienna-bc5-nc6", "freq": 0.9, "name": "2…Bc5 3.Nf3 Nc6: Nxe5 fork",
         "moves": "1.e4 e5 2.Nc3 Bc5 3.Nf3 Nc6 4.Nxe5 Nxe5 5.d4 Bxd4 6.Qxd4 d6 7.Bf4 Qf6 8.Qd2"},
        {"id": "vienna-nc6-bb4", "freq": 0.81, "name": "2…Nc6 and 3…Bb4",
         "moves": "1.e4 e5 2.Nc3 Nc6 3.Bc4 Bb4 4.d3 Bxc3+ 5.bxc3 Nf6 6.Ne2 O-O 7.O-O d5 8.exd5"},
        {"id": "vienna-bc5-exf4", "freq": 0.76, "name": "3…Nf6 4.d3 Bc5 5.f4 exf4",
         "moves": "1.e4 e5 2.Nc3 Nc6 3.Bc4 Nf6 4.d3 Bc5 5.f4 exf4 6.Bxf4 d6 7.Nf3 Bg4 8.Qd2"},
        {"id": "vienna-nf6-d6", "freq": 0.74, "name": "3…Nf6 4.d3 d6",
         "moves": "1.e4 e5 2.Nc3 Nc6 3.Bc4 Nf6 4.d3 d6 5.f4 exf4 6.Bxf4 Be7 7.Nf3 O-O 8.O-O"},
        {"id": "vienna-bc5-nf6", "freq": 0.73, "name": "2…Bc5 3.Nf3 Nf6: Nxe5",
         "moves": "1.e4 e5 2.Nc3 Bc5 3.Nf3 Nf6 4.Nxe5 Nc6 5.Nxc6 dxc6 6.h3 h5 7.d3 Qd6 8.Qf3"},
        {"id": "vienna-nf6-be7", "freq": 0.64, "name": "3…Nf6 4.d3 Be7",
         "moves": "1.e4 e5 2.Nc3 Nc6 3.Bc4 Nf6 4.d3 Be7 5.f4 d6 6.Nf3 O-O 7.O-O Bg4 8.h3"},
        {"id": "vienna-d6-c6", "freq": 0.62, "name": "2…d6 and 3…c6",
         "moves": "1.e4 e5 2.Nc3 d6 3.Bc4 c6 4.d3 h6 5.f4 exf4 6.Bxf4 Nf6 7.Nf3 Be7 8.O-O"},
        {"id": "vienna-d6-be6", "freq": 0.57, "name": "2…d6 and 3…Be6",
         "moves": "1.e4 e5 2.Nc3 d6 3.Bc4 Be6 4.Bxe6 fxe6 5.d3 Nf6 6.Nge2 Be7 7.O-O O-O 8.f4"},
        {"id": "vienna-d6-nc6", "freq": 0.56, "name": "2…d6 and 3…Nc6",
         "moves": "1.e4 e5 2.Nc3 d6 3.Bc4 Nc6 4.d3 Nf6 5.f4 exf4 6.Bxf4 Be7 7.Nf3 O-O 8.O-O"},
        {"id": "vienna-d6-be7", "freq": 0.55, "name": "2…d6 and 3…Be7",
         "moves": "1.e4 e5 2.Nc3 d6 3.Bc4 Be7 4.d3 Nf6 5.f4 exf4 6.Bxf4 O-O 7.Nf3 Nc6 8.O-O"},
    ]},
    {"id": "queens-gambit", "name": "Queen's Gambit", "colour": "white", "tabiya": 2, "preview": 3, "style": "Classical, Positional", "lines": [
        {"id": "queens-gambit-dxc4-nf6", "freq": 2.6, "name": "Accepted: 3…Nf6 4.e4",
         "moves": "1.d4 d5 2.c4 dxc4 3.Nc3 Nf6 4.e4 e6 5.Bxc4 Bb4 6.f3 O-O 7.Ne2 Nc6 8.O-O"},
        {"id": "queens-gambit-nxd5-nf6", "freq": 2.4, "name": "Marshall 2…Nf6: 4…Nf6",
         "moves": "1.d4 d5 2.c4 Nf6 3.cxd5 Nxd5 4.e4 Nf6 5.Nc3 e6 6.Nf3 Bb4 7.Bd3 O-O 8.e5"},
        {"id": "queens-gambit-nxd5-nb6", "freq": 2.4, "name": "Marshall 2…Nf6: 4…Nb6",
         "moves": "1.d4 d5 2.c4 Nf6 3.cxd5 Nxd5 4.e4 Nb6 5.Nc3 e6 6.Nf3 Bb4 7.Bd3 O-O 8.e5"},
        {"id": "queens-gambit-dxc4-e6", "freq": 2.2, "name": "Accepted: 3…e6 4.e4",
         "moves": "1.d4 d5 2.c4 dxc4 3.Nc3 e6 4.e4 Bb4 5.Bxc4 Bxc3+ 6.bxc3 Nf6 7.e5 Nd5 8.Bd2"},
        {"id": "queens-gambit-nf6-bb4", "freq": 2, "name": "Declined: Ragozin 4…Bb4",
         "moves": "1.d4 d5 2.c4 e6 3.Nc3 Nf6 4.Nf3 Bb4 5.Bg5 O-O 6.e3 h6 7.Bh4 Nbd7 8.Bd3"},
        {"id": "queens-gambit-c6-e6", "freq": 1.7, "name": "Slav 2…c6 3…e6",
         "moves": "1.d4 d5 2.c4 c6 3.Nc3 e6 4.Nf3 Nf6 5.Bg5 Be7 6.e3 O-O 7.Bd3 Nbd7 8.O-O"},
        {"id": "queens-gambit-nf6-qxd5", "freq": 1.5, "name": "Marshall 2…Nf6: 3…Qxd5",
         "moves": "1.d4 d5 2.c4 Nf6 3.cxd5 Qxd5 4.Nc3 Qd8 5.Nf3 e6 6.e4 Bb4 7.Bd3 O-O 8.e5"},
        {"id": "queens-gambit-nf6-be7", "freq": 1.5, "name": "Declined: Orthodox 4…Be7",
         "moves": "1.d4 d5 2.c4 e6 3.Nc3 Nf6 4.Nf3 Be7 5.Bg5 O-O 6.e3 h6 7.Bh4 b6 8.cxd5"},
        {"id": "queens-gambit-nf6-e6", "freq": 1.4, "name": "Slav 3…Nf6 4…e6",
         "moves": "1.d4 d5 2.c4 c6 3.Nc3 Nf6 4.Nf3 e6 5.Bg5 Be7 6.e3 O-O 7.Bd3 Nbd7 8.O-O"},
        {"id": "queens-gambit-e6-c6", "freq": 1.4, "name": "Declined: 3…c6 Semi-Slav",
         "moves": "1.d4 d5 2.c4 e6 3.Nc3 c6 4.Nf3 Nf6 5.Bg5 Be7 6.e3 O-O 7.Bd3 Nbd7 8.O-O"},
        {"id": "queens-gambit-e6-bb4", "freq": 1.3, "name": "Declined: 3…Bb4",
         "moves": "1.d4 d5 2.c4 e6 3.Nc3 Bb4 4.Nf3 Nf6 5.Bg5 O-O 6.e3 h6 7.Bh4 Nbd7 8.Bd3"},
        {"id": "queens-gambit-dxc4-nc6", "freq": 1.2, "name": "Accepted: 3…Nc6 4.d5",
         "moves": "1.d4 d5 2.c4 dxc4 3.Nc3 Nc6 4.d5 Ne5 5.f4 Ng6 6.e4 e6 7.Bxc4 exd5 8.Bxd5"},
        {"id": "queens-gambit-c6-bf5", "freq": 1.2, "name": "Slav 3…Bf5: Qb3",
         "moves": "1.d4 d5 2.c4 c6 3.Nc3 Bf5 4.Qb3 Qb6 5.Qxb6 axb6 6.cxd5 cxd5 7.Nxd5 Na6 8.Nxb6"},
        {"id": "queens-gambit-nf6-bf5", "freq": 1.2, "name": "Slav 4…Bf5",
         "moves": "1.d4 d5 2.c4 c6 3.Nc3 Nf6 4.Nf3 Bf5 5.cxd5 cxd5 6.Qb3 b6 7.e4 dxe4 8.Ne5"},
        {"id": "queens-gambit-nf6-bg4", "freq": 1.1, "name": "Slav 4…Bg4: Ne5",
         "moves": "1.d4 d5 2.c4 c6 3.Nc3 Nf6 4.Nf3 Bg4 5.Ne5 Bh5 6.cxd5 cxd5 7.Qb3 b6 8.e4"},
        {"id": "queens-gambit-dxc4-c6", "freq": 1.1, "name": "Accepted: 3…c6 4.a4",
         "moves": "1.d4 d5 2.c4 dxc4 3.Nc3 c6 4.a4 Nf6 5.e3 Bf5 6.Bxc4 e6 7.Nf3 Bb4 8.O-O"},
        {"id": "queens-gambit-nf6-c5", "freq": 0.97, "name": "Declined: Semi-Tarrasch 4…c5",
         "moves": "1.d4 d5 2.c4 e6 3.Nc3 Nf6 4.Nf3 c5 5.cxd5 exd5 6.Bg5 Be7 7.e3 O-O 8.dxc5"},
        {"id": "queens-gambit-e6-dxc4", "freq": 0.94, "name": "Declined: 3…dxc4 4.e4",
         "moves": "1.d4 d5 2.c4 e6 3.Nc3 dxc4 4.e4 Bb4 5.Bxc4 Bxc3+ 6.bxc3 Nf6 7.e5 Nd5 8.Bd2"},
        {"id": "queens-gambit-e6-c5", "freq": 0.8, "name": "Tarrasch 3…c5",
         "moves": "1.d4 d5 2.c4 e6 3.Nc3 c5 4.cxd5 exd5 5.Nf3 Nf6 6.Bg5 Be7 7.e3 O-O 8.dxc5"},
        {"id": "queens-gambit-dxc4-bf5", "freq": 0.8, "name": "Accepted: 3…Bf5 4.e4",
         "moves": "1.d4 d5 2.c4 dxc4 3.Nc3 Bf5 4.e4 Bg6 5.Bxc4 e6 6.Nf3 Bb4 7.Qa4+ Nc6 8.d5"},
    ]},
    {"id": "kid", "name": "King's Indian Defence", "colour": "black", "tabiya": 1, "preview": 6, "style": "Counterattack, Sharp", "lines": [
        {"id": "kid-london-bd3", "freq": 2.1, "name": "Against the London, 5.Bd3",
         "moves": "1.d4 Nf6 2.Bf4 g6 3.e3 Bg7 4.Nf3 O-O 5.Bd3 d6 6.c3 Nh5 7.Bg3 Nxg3 8.hxg3 e5"},
        {"id": "kid-nc3", "freq": 2, "name": "2.Nc3 and 3.e4: Pirc style",
         "moves": "1.d4 Nf6 2.Nc3 g6 3.e4 d6 4.Nf3 Bg7 5.Bc4 O-O 6.O-O Nxe4 7.Nxe4 d5 8.Bxd5 Qxd5"},
        {"id": "kid-e3", "freq": 1.9, "name": "2.e3 quiet setup",
         "moves": "1.d4 Nf6 2.e3 g6 3.Nf3 Bg7 4.Bd3 O-O 5.O-O d6 6.Nbd2 Nbd7 7.Re1 e5 8.dxe5 dxe5"},
        {"id": "kid-nc3-nf3", "freq": 1.7, "name": "Classical 3.Nc3 4.Nf3",
         "moves": "1.d4 Nf6 2.c4 g6 3.Nc3 Bg7 4.Nf3 O-O 5.e4 d6 6.Be2 e5 7.d5 a5 8.O-O Na6"},
        {"id": "kid-e4-nf3", "freq": 1.5, "name": "Classical 4.e4 5.Nf3",
         "moves": "1.d4 Nf6 2.c4 g6 3.Nc3 Bg7 4.e4 d6 5.Nf3 O-O 6.Be2 e5 7.d5 a5 8.O-O Na6"},
        {"id": "kid-c4-nf3", "freq": 1.1, "name": "Classical via 3.Nf3",
         "moves": "1.d4 Nf6 2.c4 g6 3.Nf3 Bg7 4.Nc3 O-O 5.e4 d6 6.Be2 e5 7.d5 a5 8.O-O Na6"},
        {"id": "kid-bf4-nf3", "freq": 0.89, "name": "Against the London, 3.Nf3",
         "moves": "1.d4 Nf6 2.Bf4 g6 3.Nf3 Bg7 4.e3 O-O 5.Bd3 d6 6.c3 Nh5 7.Bg3 Nxg3 8.hxg3 e5"},
        {"id": "kid-bf4-nc3", "freq": 0.88, "name": "Against the London, 3.Nc3",
         "moves": "1.d4 Nf6 2.Bf4 g6 3.Nc3 Bg7 4.e4 O-O 5.Qd2 d5 6.e5 Ne4 7.Nxe4 dxe4 8.O-O-O c5"},
        {"id": "kid-nf3-bf4", "freq": 0.85, "name": "2.Nf3 3.Bf4 London",
         "moves": "1.d4 Nf6 2.Nf3 g6 3.Bf4 Bg7 4.e3 O-O 5.Bd3 d6 6.c3 Nh5 7.Bg3 Nxg3 8.hxg3 e5"},
        {"id": "kid-nf3-c4", "freq": 0.82, "name": "Classical via 2.Nf3",
         "moves": "1.d4 Nf6 2.Nf3 g6 3.c4 Bg7 4.Nc3 O-O 5.e4 d6 6.Be2 e5 7.d5 a5 8.O-O Na6"},
        {"id": "kid-e4-f4", "freq": 0.77, "name": "Four Pawns Attack 5.f4",
         "moves": "1.d4 Nf6 2.c4 g6 3.Nc3 Bg7 4.e4 d6 5.f4 O-O 6.Nf3 c5 7.d5 e6 8.Bd3 exd5"},
        {"id": "kid-nc3-bg5", "freq": 0.68, "name": "Smyslov 4.Bg5",
         "moves": "1.d4 Nf6 2.c4 g6 3.Nc3 Bg7 4.Bg5 O-O 5.e3 d6 6.Nf3 Nbd7 7.Bd3 c5 8.d5 a6"},
        {"id": "kid-nf3-e3", "freq": 0.67, "name": "2.Nf3 3.e3 Colle",
         "moves": "1.d4 Nf6 2.Nf3 g6 3.e3 Bg7 4.Bd3 O-O 5.O-O d6 6.Nbd2 Nbd7 7.Re1 e5 8.dxe5 dxe5"},
        {"id": "kid-samisch-d5", "freq": 0.54, "name": "Sämisch, 7.d5",
         "moves": "1.d4 Nf6 2.c4 g6 3.Nc3 Bg7 4.e4 d6 5.f3 O-O 6.Be3 c5 7.d5 e6 8.Qd2 exd5"},
    ]},
    {"id": "pirc", "name": "Pirc Defence", "colour": "black", "tabiya": 1, "style": "Flexible, Counterattack", "lines": [
        {"id": "pirc-nc3-d4", "freq": 5.8, "name": "Classical via 2.Nf3, 5.Bc4",
         "moves": "1.e4 d6 2.Nf3 Nf6 3.Nc3 g6 4.d4 Bg7 5.Bc4 O-O 6.O-O Nxe4 7.Nxe4 d5 8.Bxd5 Qxd5"},
        {"id": "pirc-nc3-nf3", "freq": 5.7, "name": "Classical 4.Nf3 5.Bc4",
         "moves": "1.e4 d6 2.d4 Nf6 3.Nc3 g6 4.Nf3 Bg7 5.Bc4 O-O 6.O-O Nxe4 7.Nxe4 d5 8.Bxd5 Qxd5"},
        {"id": "pirc-nc3-bg5", "freq": 3.6, "name": "Byrne 4.Bg5",
         "moves": "1.e4 d6 2.d4 Nf6 3.Nc3 g6 4.Bg5 Bg7 5.Nf3 O-O 6.Qd2 c6 7.Bh6 b5 8.Bxg7 Kxg7"},
        {"id": "pirc-f4", "freq": 3.4, "name": "2.f4: …e5 setup",
         "moves": "1.e4 d6 2.f4 Nf6 3.Nc3 e5 4.Nf3 Nc6 5.Bc4 Be7 6.O-O O-O 7.d3 Bg4 8.h3 Bxf3"},
        {"id": "pirc-nc3", "freq": 3.1, "name": "2.Nc3: Classical with 5.Bc4",
         "moves": "1.e4 d6 2.Nc3 Nf6 3.d4 g6 4.Nf3 Bg7 5.Bc4 O-O 6.O-O Nxe4 7.Nxe4 d5 8.Bxd5 Qxd5"},
        {"id": "pirc-nc3-bc4", "freq": 2.8, "name": "Two Knights 4.Bc4",
         "moves": "1.e4 d6 2.Nf3 Nf6 3.Nc3 g6 4.Bc4 Bg7 5.d3 O-O 6.Bg5 c6 7.Qd2 b5 8.Bb3 a5"},
        {"id": "pirc-austrian", "freq": 2.6, "name": "Austrian Attack",
         "moves": "1.e4 d6 2.d4 Nf6 3.Nc3 g6 4.f4 Bg7 5.Nf3 O-O 6.Bd3 Nc6 7.O-O e5 8.fxe5 dxe5"},
        {"id": "pirc-bd3-d5", "freq": 2.3, "name": "3.Bd3 e5 4.d5",
         "moves": "1.e4 d6 2.d4 Nf6 3.Bd3 e5 4.d5 g6 5.c4 Bg7 6.Nc3 O-O 7.Nge2 a5 8.O-O Na6"},
        {"id": "pirc-bc4-d3", "freq": 2.1, "name": "Bishop's 2.Bc4, quiet 3.d3",
         "moves": "1.e4 d6 2.Bc4 Nf6 3.d3 g6 4.Nf3 Bg7 5.O-O O-O 6.Nc3 c6 7.Bg5 b5 8.Bb3 a5"},
        {"id": "pirc-nf3-d3", "freq": 2, "name": "Quiet 2.Nf3 and 3.d3",
         "moves": "1.e4 d6 2.Nf3 Nf6 3.d3 g6 4.Be2 Bg7 5.O-O O-O 6.Nc3 c5 7.Bg5 Nc6 8.Qd2 Re8"},
        {"id": "pirc-nf3-e5", "freq": 1.8, "name": "Early 3.e5 push",
         "moves": "1.e4 d6 2.Nf3 Nf6 3.e5 dxe5 4.Nxe5 Nbd7 5.Nxd7 Bxd7 6.Bc4 g6 7.O-O Bg7 8.d4 O-O"},
        {"id": "pirc-nc3-be3", "freq": 1.7, "name": "150 Attack 4.Be3",
         "moves": "1.e4 d6 2.d4 Nf6 3.Nc3 g6 4.Be3 c6 5.Qd2 b5 6.f3 Bg7 7.O-O-O Qa5 8.Kb1 Nbd7"},
        {"id": "pirc-nf3-bc4", "freq": 1.5, "name": "2.Nf3 3.Bc4: …Nxe4 trick",
         "moves": "1.e4 d6 2.Nf3 Nf6 3.Bc4 Nxe4 4.d3 Nf6 5.Ng5 d5 6.Bb3 g6 7.O-O Bg7 8.c4 dxc4"},
        {"id": "pirc-bd3-c3", "freq": 1.4, "name": "3.Bd3 e5 4.c3",
         "moves": "1.e4 d6 2.d4 Nf6 3.Bd3 e5 4.c3 d5 5.dxe5 Nxe4 6.Bxe4 dxe4 7.Qxd8+ Kxd8 8.Nd2 Nd7"},
        {"id": "pirc-nc3-bd3", "freq": 1.4, "name": "Classical 4.Bd3",
         "moves": "1.e4 d6 2.d4 Nf6 3.Nc3 g6 4.Bd3 Bg7 5.Nf3 O-O 6.O-O Nc6 7.Be3 Ng4 8.h3 Nxe3"},
        {"id": "pirc-bd3-dxe5", "freq": 1.3, "name": "3.Bd3 e5 4.dxe5",
         "moves": "1.e4 d6 2.d4 Nf6 3.Bd3 e5 4.dxe5 dxe5 5.Nf3 Nbd7 6.O-O Be7 7.Nc3 O-O 8.Bg5 c6"},
        {"id": "pirc-bc4-nc3", "freq": 1.3, "name": "Bishop's 2.Bc4 3.Nc3",
         "moves": "1.e4 d6 2.Bc4 Nf6 3.Nc3 g6 4.d3 Bg7 5.Bg5 O-O 6.Nf3 c6 7.Qd2 b5 8.Bb3 a5"},
        {"id": "pirc-nc3-bc4-b", "freq": 1.2, "name": "Kholmov 4.Bc4",
         "moves": "1.e4 d6 2.d4 Nf6 3.Nc3 g6 4.Bc4 Bg7 5.Nf3 O-O 6.O-O Nxe4 7.Nxe4 d5 8.Bxd5 Qxd5"},
    ]},
    {"id": "french", "name": "French Defence", "colour": "black", "tabiya": 1, "preview": 4, "style": "Solid, Counterattack", "lines": [
        {"id": "french-exd5-nf3", "freq": 3.5, "name": "Exchange 4.Nf3",
         "moves": "1.e4 e6 2.d4 d5 3.exd5 exd5 4.Nf3 Nf6 5.Bd3 Bd6 6.O-O O-O 7.Bg5 Bg4 8.Nbd2 Nbd7"},
        {"id": "french-nc3", "freq": 3.2, "name": "2.Nc3 and 3.exd5",
         "moves": "1.e4 e6 2.Nc3 d5 3.exd5 exd5 4.d4 Nf6 5.Nf3 Bd6 6.Bg5 c6 7.Bd3 O-O 8.O-O Bg4"},
        {"id": "french-nc3-e5", "freq": 2.8, "name": "Steinitz 4.e5 5.f4",
         "moves": "1.e4 e6 2.d4 d5 3.Nc3 Nf6 4.e5 Nfd7 5.f4 c5 6.Nf3 Nc6 7.Be3 Qb6 8.Na4 Qa5+"},
        {"id": "french-exd5-bd3", "freq": 2.7, "name": "2.Nf3 Exchange, 5.Bd3",
         "moves": "1.e4 e6 2.Nf3 d5 3.exd5 exd5 4.d4 Nf6 5.Bd3 Bd6 6.O-O O-O 7.Bg5 Bg4 8.Nbd2 Nbd7"},
        {"id": "french-e5-nf3", "freq": 2.2, "name": "Advance 4.Nf3 5.Bb5",
         "moves": "1.e4 e6 2.d4 d5 3.e5 c5 4.Nf3 Nc6 5.Bb5 Bd7 6.Bxc6 Bxc6 7.O-O cxd4 8.Nxd4 Bc5"},
        {"id": "french-d4-nd2", "freq": 2, "name": "Tarrasch 3.Nd2",
         "moves": "1.e4 e6 2.d4 d5 3.Nd2 Nf6 4.e5 Nfd7 5.Bd3 c5 6.c3 Nc6 7.Ne2 cxd4 8.cxd4 f6"},
        {"id": "french-exd5-nc3", "freq": 2, "name": "2.Nf3 Exchange, 5.Nc3",
         "moves": "1.e4 e6 2.Nf3 d5 3.exd5 exd5 4.d4 Nf6 5.Nc3 Bd6 6.Bg5 c6 7.Bd3 O-O 8.O-O Bg4"},
        {"id": "french-exd5-nc3-b", "freq": 1.9, "name": "Exchange 4.Nc3",
         "moves": "1.e4 e6 2.d4 d5 3.exd5 exd5 4.Nc3 Nf6 5.Nf3 Bd6 6.Bg5 c6 7.Bd3 O-O 8.O-O Bg4"},
        {"id": "french-f4-e5", "freq": 1.8, "name": "La Bourdonnais 2.f4 3.e5",
         "moves": "1.e4 e6 2.f4 d5 3.e5 c5 4.Nf3 Nc6 5.Bb5 Bd7 6.Bxc6 Bxc6 7.O-O Ne7 8.c3 d4"},
        {"id": "french-e5-d4", "freq": 1.6, "name": "Two Knights 3.e5 4.d4",
         "moves": "1.e4 e6 2.Nf3 d5 3.e5 c5 4.d4 Nc6 5.Bb5 Bd7 6.Bxc6 Bxc6 7.O-O cxd4 8.Nxd4 Bc5"},
        {"id": "french-nc3-bg5", "freq": 1.4, "name": "Classical 4.Bg5",
         "moves": "1.e4 e6 2.d4 d5 3.Nc3 Nf6 4.Bg5 Be7 5.e5 Nfd7 6.Bxe7 Qxe7 7.f4 a6 8.Nf3 c5"},
        {"id": "french-exd5-bd3-b", "freq": 1.3, "name": "Exchange 4.Bd3",
         "moves": "1.e4 e6 2.d4 d5 3.exd5 exd5 4.Bd3 Nf6 5.Nf3 Bd6 6.O-O O-O 7.Bg5 Bg4 8.Nbd2 Nbd7"},
        {"id": "french-exd5-c4", "freq": 1.3, "name": "Exchange 4.c4",
         "moves": "1.e4 e6 2.d4 d5 3.exd5 exd5 4.c4 Nf6 5.Nc3 Bb4 6.Nf3 O-O 7.Be2 dxc4 8.O-O Bxc3"},
        {"id": "french-e5-c3", "freq": 1.2, "name": "Two Knights 3.e5 4.c3",
         "moves": "1.e4 e6 2.Nf3 d5 3.e5 c5 4.c3 Nc6 5.d4 Qb6 6.Bd3 Bd7 7.O-O cxd4 8.cxd4 Nxd4"},
        {"id": "french-nf3-bd3", "freq": 1.2, "name": "Advance 5.Nf3 6.Bd3: win d4",
         "moves": "1.e4 e6 2.d4 d5 3.e5 c5 4.c3 Nc6 5.Nf3 Qb6 6.Bd3 Bd7 7.O-O cxd4 8.cxd4 Nxd4"},
        {"id": "french-exd5-bg5", "freq": 1.1, "name": "2.Nf3 Exchange, 5.Bg5",
         "moves": "1.e4 e6 2.Nf3 d5 3.exd5 exd5 4.d4 Nf6 5.Bg5 Be7 6.Bd3 O-O 7.O-O Bg4 8.Nbd2 Nbd7"},
        {"id": "french-nf3-nc3", "freq": 1.1, "name": "Two Knights 2.Nf3 3.Nc3",
         "moves": "1.e4 e6 2.Nf3 d5 3.Nc3 Nf6 4.e5 Nfd7 5.d4 c5 6.Be3 Nc6 7.Bb5 cxd4 8.Nxd4 Ncxe5"},
        {"id": "french-c3-bb5", "freq": 1.1, "name": "Advance 4.c3 5.Bb5",
         "moves": "1.e4 e6 2.d4 d5 3.e5 c5 4.c3 Nc6 5.Bb5 Bd7 6.Bxc6 bxc6 7.Nf3 cxd4 8.cxd4 c5"},
        {"id": "french-nf3-be2", "freq": 1, "name": "Advance 5.Nf3 6.Be2",
         "moves": "1.e4 e6 2.d4 d5 3.e5 c5 4.c3 Nc6 5.Nf3 Qb6 6.Be2 cxd4 7.cxd4 Nge7 8.O-O Nf5"},
        {"id": "french-f4-exd5", "freq": 1, "name": "La Bourdonnais 2.f4 3.exd5",
         "moves": "1.e4 e6 2.f4 d5 3.exd5 exd5 4.Nf3 Nf6 5.d4 Bd6 6.Bd3 O-O 7.O-O c5 8.c3 Nc6"},
    ]},
    {"id": "scandinavian", "name": "Scandinavian Defence", "colour": "black", "tabiya": 1, "preview": 4, "style": "Active, Gambits", "lines": [
        {"id": "scandinavian-nxd5-nf3", "freq": 5.7, "name": "Modern 3.Nc3: knights off, 5.Nf3",
         "moves": "1.e4 d5 2.exd5 Nf6 3.Nc3 Nxd5 4.Nxd5 Qxd5 5.Nf3 Bg4 6.Be2 Nc6 7.O-O O-O-O 8.d3 e5"},
        {"id": "scandinavian-nf3", "freq": 3.5, "name": "Tennison Gambit 2.Nf3 dxe4 3.Ng5",
         "moves": "1.e4 d5 2.Nf3 dxe4 3.Ng5 Bf5 4.Nc3 Nf6 5.Qe2 Nc6 6.Ngxe4 Nd4 7.Nxf6+ gxf6 8.Qh5 Nxc2+"},
        {"id": "scandinavian-d4-be2", "freq": 3.2, "name": "Portuguese Gambit: 4.Be2",
         "moves": "1.e4 d5 2.exd5 Nf6 3.d4 Bg4 4.Be2 Bxe2 5.Nxe2 Qxd5 6.O-O Nc6 7.Nbc3 Qh5 8.Ng3 Qxd1"},
        {"id": "scandinavian-nxd5-d4", "freq": 2.4, "name": "Modern 3.Nc3: knights off, 5.d4",
         "moves": "1.e4 d5 2.exd5 Nf6 3.Nc3 Nxd5 4.Nxd5 Qxd5 5.d4 Nc6 6.Nf3 Bg4 7.Be2 O-O-O 8.c3 e5"},
        {"id": "scandinavian-nf3-d4", "freq": 2.3, "name": "Modern 3.Nf3 4.d4",
         "moves": "1.e4 d5 2.exd5 Nf6 3.Nf3 Nxd5 4.d4 g6 5.c4 Nb6 6.Nc3 Bg7 7.Be3 O-O 8.Be2 Bg4"},
        {"id": "scandinavian-nf3-bc4", "freq": 2.2, "name": "Modern 3.Nf3 4.Bc4",
         "moves": "1.e4 d5 2.exd5 Nf6 3.Nf3 Nxd5 4.Bc4 Bg4 5.O-O e6 6.h3 Bh5 7.d4 Be7 8.c3 O-O"},
        {"id": "scandinavian-d4-f3", "freq": 2.1, "name": "Portuguese Gambit: 4.f3",
         "moves": "1.e4 d5 2.exd5 Nf6 3.d4 Bg4 4.f3 Bf5 5.c4 e6 6.dxe6 Nc6 7.exf7+ Kxf7 8.d5 Nb4"},
        {"id": "scandinavian-c4-d4", "freq": 2.1, "name": "Icelandic Gambit: 5.d4",
         "moves": "1.e4 d5 2.exd5 Nf6 3.c4 e6 4.dxe6 Bxe6 5.d4 Bb4+ 6.Nc3 Ne4 7.Bd2 Qxd4 8.Nxe4 Qxe4+"},
        {"id": "scandinavian-nc3-bc4", "freq": 1.9, "name": "Modern 3.Nc3 4.Bc4",
         "moves": "1.e4 d5 2.exd5 Nf6 3.Nc3 Nxd5 4.Bc4 c6 5.Nf3 Bg4 6.O-O e6 7.h3 Bh5 8.d4 Be7"},
        {"id": "scandinavian-e5-nf3", "freq": 1.9, "name": "Advance 2.e5 c5 3.Nf3",
         "moves": "1.e4 d5 2.e5 c5 3.Nf3 Nc6 4.Bb5 Bg4 5.Bxc6+ bxc6 6.h3 Bxf3 7.Qxf3 e6 8.O-O Ne7"},
        {"id": "scandinavian-e5-d4", "freq": 1.8, "name": "Advance 2.e5 c5 3.d4",
         "moves": "1.e4 d5 2.e5 c5 3.d4 cxd4 4.Qxd4 Nc6 5.Bb5 e6 6.Bxc6+ bxc6 7.Nf3 c5 8.Qa4+ Bd7"},
        {"id": "scandinavian-d4-nf3", "freq": 1.7, "name": "Portuguese Gambit: 4.Nf3",
         "moves": "1.e4 d5 2.exd5 Nf6 3.d4 Bg4 4.Nf3 Qxd5 5.Be2 Nc6 6.c4 Qh5 7.d5 O-O-O 8.Qa4 Ne5"},
        {"id": "scandinavian-nc3-nf3", "freq": 1.7, "name": "Modern 3.Nc3 4.Nf3",
         "moves": "1.e4 d5 2.exd5 Nf6 3.Nc3 Nxd5 4.Nf3 Nxc3 5.bxc3 g6 6.d4 Bg7 7.Bc4 O-O 8.O-O c5"},
        {"id": "scandinavian-c4-nf3", "freq": 1.7, "name": "Icelandic Gambit: 5.Nf3",
         "moves": "1.e4 d5 2.exd5 Nf6 3.c4 e6 4.dxe6 Bxe6 5.Nf3 Qe7 6.Be2 Bxc4 7.d3 Ba6 8.O-O Nc6"},
        {"id": "scandinavian-e5-f4", "freq": 1.6, "name": "Advance 2.e5 c5 3.f4",
         "moves": "1.e4 d5 2.e5 c5 3.f4 Nc6 4.Nf3 Bg4 5.Be2 e6 6.O-O Nge7 7.c3 Nf5 8.d4 Qb6"},
        {"id": "scandinavian-e5-c3", "freq": 1.5, "name": "Advance 2.e5 c5 3.c3",
         "moves": "1.e4 d5 2.e5 c5 3.c3 Nc6 4.d4 Bf5 5.Nf3 e6 6.Bb5 Qb6 7.Bxc6+ bxc6 8.O-O cxd4"},
        {"id": "scandinavian-nc3-d4", "freq": 1.5, "name": "Modern 3.Nc3 4.d4",
         "moves": "1.e4 d5 2.exd5 Nf6 3.Nc3 Nxd5 4.d4 Nxc3 5.bxc3 g6 6.Nf3 Bg7 7.Bc4 O-O 8.O-O c5"},
        {"id": "scandinavian-c4-b3", "freq": 1.3, "name": "Icelandic Gambit: 5.b3",
         "moves": "1.e4 d5 2.exd5 Nf6 3.c4 e6 4.dxe6 Bxe6 5.b3 Bc5 6.Bb2 Ne4 7.d4 Bb4+ 8.Ke2 Bg4+"},
        {"id": "scandinavian-c4-nc3", "freq": 1.2, "name": "Icelandic Gambit: 5.Nc3",
         "moves": "1.e4 d5 2.exd5 Nf6 3.c4 e6 4.dxe6 Bxe6 5.Nc3 Nc6 6.Nf3 Bc5 7.Be2 O-O 8.O-O Re8"},
    ]},
    {"id": "caro", "name": "Caro-Kann Defence", "colour": "black", "tabiya": 1, "style": "Solid, Positional", "lines": [
        {"id": "caro-d4-nc3", "freq": 5.1, "name": "Classical 3.Nc3 …Bf5",
         "moves": "1.e4 c6 2.d4 d5 3.Nc3 dxe4 4.Nxe4 Bf5 5.Ng3 Bg6 6.Nf3 Nd7 7.Bd3 Bxd3 8.Qxd3 e6"},
        {"id": "caro-two-knights-exd5", "freq": 3.9, "name": "Two Knights, 3.exd5",
         "moves": "1.e4 c6 2.Nc3 d5 3.exd5 cxd5 4.d4 Nc6 5.Nf3 Bg4 6.Be2 e6 7.O-O Nf6 8.h3 Bh5"},
        {"id": "caro-2nf3-be2", "freq": 3.7, "name": "2.Nf3 and 3.e5, 5.Be2",
         "moves": "1.e4 c6 2.Nf3 d5 3.e5 Bg4 4.d4 e6 5.Be2 c5 6.c3 Nc6 7.O-O Nge7 8.h3 Bxf3"},
        {"id": "caro-e5-nf3", "freq": 3.2, "name": "Advance 4.Nf3",
         "moves": "1.e4 c6 2.d4 d5 3.e5 Bf5 4.Nf3 e6 5.Bd3 Bxd3 6.Qxd3 c5 7.c3 Nc6 8.O-O Qb6"},
        {"id": "caro-bc4-bb3", "freq": 3, "name": "Hillbilly 2.Bc4 4.Bb3: …Nxd4 trick",
         "moves": "1.e4 c6 2.Bc4 d5 3.exd5 cxd5 4.Bb3 Nf6 5.d4 Nc6 6.Nf3 Bg4 7.h3 Bxf3 8.Qxf3 Nxd4"},
        {"id": "caro-advance-bd3", "freq": 2.7, "name": "Advance, 4.Bd3",
         "moves": "1.e4 c6 2.d4 d5 3.e5 Bf5 4.Bd3 Bxd3 5.Qxd3 e6 6.Nf3 c5 7.c3 Nc6 8.O-O Qb6"},
        {"id": "caro-exchange-nf3", "freq": 2.4, "name": "Exchange, 4.Nf3",
         "moves": "1.e4 c6 2.d4 d5 3.exd5 cxd5 4.Nf3 Nc6 5.Bb5 e6 6.O-O Bd6 7.Re1 Ne7 8.Bg5 O-O"},
        {"id": "caro-2nf3-exd5", "freq": 2.3, "name": "2.Nf3 and 3.exd5",
         "moves": "1.e4 c6 2.Nf3 d5 3.exd5 cxd5 4.d4 Nc6 5.Bb5 e6 6.O-O Bd6 7.Re1 Ne7 8.Bg5 O-O"},
        {"id": "caro-exd5-nc3", "freq": 2, "name": "2.Nf3 Exchange, 5.Nc3",
         "moves": "1.e4 c6 2.Nf3 d5 3.exd5 cxd5 4.d4 Nc6 5.Nc3 Bg4 6.Be2 e6 7.O-O Nf6 8.h3 Bh5"},
        {"id": "caro-nf3-nc3", "freq": 1.7, "name": "Two Knights 3.Nc3 Bg4",
         "moves": "1.e4 c6 2.Nf3 d5 3.Nc3 Bg4 4.h3 Bxf3 5.Qxf3 e6 6.d4 Nf6 7.e5 Nfd7 8.Bd3 c5"},
        {"id": "caro-exchange-nc3", "freq": 1.6, "name": "Exchange, 4.Nc3",
         "moves": "1.e4 c6 2.d4 d5 3.exd5 cxd5 4.Nc3 Nc6 5.Nf3 Bg4 6.Be2 e6 7.O-O Nf6 8.h3 Bh5"},
        {"id": "caro-exd5-c4", "freq": 1.6, "name": "Panov 4.c4",
         "moves": "1.e4 c6 2.d4 d5 3.exd5 cxd5 4.c4 Nf6 5.Nc3 e6 6.Nf3 Bb4 7.Bd2 O-O 8.a3 Bxc3"},
        {"id": "caro-exchange-h3", "freq": 1.5, "name": "Exchange, 6.h3",
         "moves": "1.e4 c6 2.d4 d5 3.exd5 cxd5 4.Bd3 Nc6 5.c3 Nf6 6.h3 g6 7.Nf3 Bf5 8.Bxf5 gxf5"},
        {"id": "caro-exd5-bd3", "freq": 1.3, "name": "2.Nf3 Exchange, 5.Bd3",
         "moves": "1.e4 c6 2.Nf3 d5 3.exd5 cxd5 4.d4 Nc6 5.Bd3 Bg4 6.c3 e6 7.O-O Nf6 8.Bg5 Be7"},
        {"id": "caro-bc4-bb5", "freq": 1.2, "name": "Hillbilly 2.Bc4 4.Bb5+",
         "moves": "1.e4 c6 2.Bc4 d5 3.exd5 cxd5 4.Bb5+ Nc6 5.Nf3 Nf6 6.Ne5 Bd7 7.Nxd7 Qxd7 8.O-O e6"},
        {"id": "caro-e5-f4", "freq": 1.1, "name": "Advance 4.f4",
         "moves": "1.e4 c6 2.d4 d5 3.e5 Bf5 4.f4 e6 5.Nf3 c5 6.c3 Nc6 7.Bb5 Qb6 8.Bxc6+ bxc6"},
        {"id": "caro-exd5-c3", "freq": 1, "name": "2.Nf3 Exchange, 5.c3",
         "moves": "1.e4 c6 2.Nf3 d5 3.exd5 cxd5 4.d4 Nc6 5.c3 Bg4 6.Be2 e6 7.O-O Nf6 8.Bg5 Be7"},
    ]},
]

# Why each move is played, keyed by the moves up to and including it. Written by hand and checked against
# Stockfish on the position; NOTES_TO_CHECK lists the ones worth a second opinion. A "white: " or "black: "
# prefix limits a note to that colour's openings, where both reach the same moves.
NOTES = {
    # London: the setup
    "d4 d5 Bf4": "The London move: get the dark-squared bishop out before e3 locks it inside your pawns.",
    "white: d4 Nf6 Bf4": "Same London plan against ...Nf6: bishop out first, then e3, Nf3 and c3.",
    "white: d4 e6 Bf4": "Against ...e6 nothing changes: get the bishop out before e3 shuts it in.",
    "d4 d5 Bf4 Nf6 e3": "Supports d4 and opens a path for the light-squared bishop. Your pawns now form a solid wall on c3, d4 and e3.",
    "d4 d5 Bf4 Nf6 e3 e6 Nf3": "Natural development that also covers e5, the square your knight wants later.",
    # London: early ...c5 and ...Qb6
    "d4 d5 Bf4 c5": "The most testing reply: Black strikes at d4 straight away, and ...Qb6 against b2 is coming.",
    "d4 d5 Bf4 c5 e3": "Back up d4 with a pawn so ...cxd4 can be met by exd4.",
    "d4 d5 Bf4 c5 e3 Nc6 c3": "Same pyramid as the main line: d4 can't be won.",
    # London: symmetrical ...Bf5
    "d4 d5 Bf4 Nf6 e3 Bf5": "Black copies you. The catch: with their bishop gone, b7 is weak.",
    "d4 d5 Bf4 Nf6 e3 Bf5 c4": "Hits d5 and opens the way for Qb3 against b7.",
    "d4 d5 Bf4 Nf6 e3 Bf5 c4 e6 Nc3": "More pressure on d5. Watch for ...Bb4 pinning this knight.",
    "d4 d5 Bf4 Nf6 e3 Bf5 c4 e6 Nc3 Bb4": "The pin: Black's bishop holds your knight to the king.",
    "d4 d5 Bf4 Nf6 e3 Bf5 c4 e6 Nc3 Bb4 Qb3": "Attacks b7 and the bishop on b4 together. Stockfish actually prefers 6.Nf3 or 6.Be2 here and rates this as slightly better for Black.",
    # London vs a King's Indian setup
    "white: d4 Nf6 Bf4 g6": "Black is going for a King's Indian setup with the bishop on g7.",
    "white: d4 Nf6 Bf4 g6 e3 Bg7 Nf3 O-O Be2": "A quiet, safe square. Your bishop on f4 already covers the important diagonal.",
    "white: d4 Nf6 Bf4 g6 e3 Bg7 Nf3 O-O Be2 d6 h3": "Gives your bishop a retreat on h2, so ...Nh5 can't trade it off, and stops ...Bg4 and ...Ng4.",
    # London vs a Caro-Kann setup
    "d4 d5 Bf4 c6 e3 Bf5": "Black's bishop leaves, and again b7 becomes a target.",
    "d4 d5 Bf4 c6 e3 Bf5 c4": "Strike at d5 and prepare Qb3, hitting b7.",
    "d4 d5 Bf4 c6 e3 Bf5 c4 e6 Nc3 Nf6 Qb3": "Attacks b7. Black has to defend it or offer a trade.",
    "d4 d5 Bf4 c6 e3 Bf5 c4 e6 Nc3 Nf6 Qb3 Qb6 c5": "The key trick: the pawn attacks Black's queen, so Black must trade on b3 and your pawns grab space on the queenside.",
    "d4 d5 Bf4 c6 e3 Bf5 c4 e6 Nc3 Nf6 Qb3 Qb6 c5 Qxb3 axb3": "Take towards the centre. The open a-file is ready for your rook, and Stockfish rates you about +1.",
    # London vs the Englund Gambit
    "d4 e5": "The Englund Gambit: Black gives up a pawn for quick development and tricks. It's objectively bad, but full of traps.",
    "d4 e5 dxe5": "Take the pawn. Your job now is to develop sensibly and not fall for a trap.",
    "d4 e5 dxe5 Nc6 Nf3": "Defends the extra pawn on e5 and develops.",
    "d4 e5 dxe5 Nc6 Nf3 Qe7": "Black piles up on e5 and sets the famous trap.",
    "d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4": "Defends e5 a second time. Now be careful about ...Qb4+.",
    "d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+": "Check, and the queen also attacks b2.",
    "d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2": "Block with the bishop, which attacks the queen.",
    "d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2": "Black grabs b2 and threatens ...Qxa1.",
    "d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3": "The safe move. Never play 6.Bc3?? here: ...Bb4! wins, because 7.Bxb4 Nxb4 and 7.Qd2 Bxc3 8.Qxc3 Qc1# both lose for you. That is the Englund trap.",
    "d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1": "Hunt the queen. It's running out of squares.",
    "d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Rb3": "Chase it again and attack the bishop on b4.",
    "black: d4 Nf6": "Develops and controls e4 without committing your d-pawn. The plan: ...g6, ...Bg7, ...d6 and castle.",
    "d4 Nf6 c4 g6": "Prepare the fianchetto. You let White build a big centre, then attack it.",
    "d4 Nf6 c4 g6 Nc3 Bg7": "The heart of the King's Indian: this bishop on the long diagonal pressures d4 and, later, White's queenside.",
    "d4 Nf6 c4 g6 Nc3 Bg7 e4 d6": "Stops e4-e5 kicking your knight and prepares ...e5.",
    "d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 O-O": "King to safety first. The fight in the centre comes next.",
    "d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 O-O Be2 e5": "The key King's Indian move: challenge the centre. After dxe5 dxe5 the queens come off, but you're fine.",
    "d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 f3": "The Sämisch: f3 protects e4 and prepares Be3, Qd2 and maybe a kingside pawn storm.",
    "d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 f3 O-O Be3 c5": "Hit the centre from the side while White's kingside pieces are still at home.",
    "d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 f4": "The Four Pawns Attack: White grabs as much space as possible. A big centre like this can become a target.",
    "d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 f4 O-O Nf3 c5": "Strike before White gets organised. The d4 pawn is undermined.",
    "d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 f4 O-O Nf3 c5 d5": "White pushes past, which leaves e5 and the long diagonal for you.",
    "d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 f4 O-O Nf3 c5 d5 e6": "Attack the head of White's pawn chain. ...exd5 opens the e-file towards White's king.",
    "black: d4 Nf6 Bf4": "The London. Your King's Indian setup works well here: the g7 bishop will aim at White's queenside.",
    "black: d4 Nf6 Bf4 g6": "Same setup as always: ...Bg7, ...O-O, ...d6.",
    "d4 Nf6 Bf4 g6 e3 Bg7 Nf3 O-O Be2 d6 h3 Nbd7": "Flexible: supports ...e5 later, or backs up ...c5.",
    "white: d4 Nf6 Nf3": "A quiet start. Stick to your King's Indian setup.",
    "white: d4 Nf6 Nf3 g6 e3": "White isn't challenging you, so just finish developing.",
    "white: e4 e5 Nc3": "The Vienna: develop the knight but keep the f-pawn free to push to f4, like a better-prepared King's Gambit.",
    "e4 e5 Nc3 Nc6": "Black defends e5 and keeps options open.",
    "e4 e5 Nc3 Nc6 Bc4": "Aims at f7, Black's weakest square. d3 and often f4 come next.",
    "e4 e5 Nc3 Nc6 Bc4 Nf6 d3": "Protects e4, so ...Nxe4 tricks don't work, and frees your other bishop.",
    "e4 e5 Nc3 Nc6 Bc4 Nf6 d3 Bc5": "Both sides' bishops aim at the other's f-pawn.",
    "e4 e5 Nc3 Nc6 Bc4 Nf6 d3 Bc5 f4": "The Vienna idea: open the f-file. Stockfish prefers the quieter 5.Nf3 and rates this slightly better for Black.",
    "e4 e5 Nc3 Nc6 Bc4 Nf6 d3 Bc5 f4 d6 Nf3": "Develop, add pressure on e5 and get ready to castle.",
    "e4 e5 Nc3 Nc6 Bc4 Bc5": "Copycat: both bishops eye the f-pawns.",
    "e4 e5 Nc3 Nc6 Bc4 Bc5 Qg4": "Hits g7, and with your bishop on c4 the f7 square too. Stockfish rates 4.Qh5 about the same.",
    "e4 e5 Nc3 Nc6 Bc4 Bc5 Qg4 g6": "Defends g7 but weakens the dark squares around Black's king.",
    "e4 e5 Nc3 Nc6 Bc4 Bc5 Qg4 g6 Qf3": "Now you threaten Qxf7 mate! Black must block with ...Nf6 or ...Qf6.",
    "e4 e5 Nc3 Nc6 Bc4 Bc5 Qg4 g6 Qf3 Nf6 Nge2": "Develop and keep f3 for the queen.",
    "white: e4 e5 Nc3 Bc5": "The bishop eyes f2.",
    "e4 e5 Nc3 Bc5 Nf3": "Attack e5 and develop.",
    "e4 e5 Nc3 Bc5 Nf3 d6 d4": "Strike the centre, gaining time on the c5 bishop.",
    "e4 e5 Nc3 Bc5 Nf3 d6 d4 exd4 Nxd4": "Recapture. Your knight sits strongly in the centre.",
    "e4 e5 Nc3 Bc5 Nf3 d6 d4 exd4 Nxd4 Nf6 Be2": "Prepare to castle. Stockfish slightly prefers 6.Bg5, pinning the knight.",
    "e4 e5 Nc3 Bc5 Nf3 d6 d4 exd4 Nxd4 Nf6 Be2 O-O O-O": "Both sides are developed, and you have more space in the centre.",
    "e4 e5 Nc3 Nf6": "Black attacks e4. This is where your gambit comes in.",
    "e4 e5 Nc3 Nf6 f4": "The Vienna Gambit: offer the f-pawn to rip open the centre and the f-file.",
    "e4 e5 Nc3 Nf6 f4 exf4": "Black takes, but now e5 kicks the knight.",
    "e4 e5 Nc3 Nf6 f4 exf4 e5": "Push with tempo: the knight has to move, usually back to g8.",
    "e4 e5 Nc3 Nf6 f4 exf4 e5 Ng8 Nf3": "Develop, cover h4 so ...Qh4+ is impossible, and prepare d4.",
    "e4 e5 Nc3 Nf6 f4 exf4 e5 Ng8 Nf3 d6 d4": "Grab the centre. You'll win back the f4 pawn later.",
    "e4 e5 Nc3 Nf6 f4 exf4 e5 Ng8 Nf3 d6 d4 dxe5 Qe2": "Pins Black's e5 pawn to the king, so it can't take on d4.",
    "e4 e5 Nc3 Nf6 f4 d5": "The main line: Black hits back in the centre instead of taking.",
    "e4 e5 Nc3 Nf6 f4 d5 fxe5": "Take. Your pawn on e5 cramps Black, and the f-file is open.",
    "e4 e5 Nc3 Nf6 f4 d5 fxe5 Nxe4 Nf3": "Develop and stop ...Qh4+.",
    "e4 e5 Nc3 Nf6 f4 d6": "Solid: Black supports e5.",
    "e4 e5 Nc3 Nf6 f4 d6 Nf3": "Develop and add pressure on e5.",
    "e4 e5 Nc3 Nf6 f4 d6 Nf3 Nc6 Bb5": "Pin the knight that defends e5.",
    "e4 e5 Nc3 Nf6 f4 d6 Nf3 Nc6 Bb5 Bd7 d3": "Solid. You're slightly better with more space.",
    "e4 e5 Nc3 Nf6 f4 Nc6": "A mistake: you can win space with fxe5, and Stockfish rates you about +1.5.",
    "e4 e5 Nc3 Nf6 f4 Nc6 fxe5": "Take, and the f6 knight is attacked.",
    "e4 e5 Nc3 Nf6 f4 Nc6 fxe5 Nxe5 d4": "Kick the knight with tempo and build a big centre.",
    "e4 e5 Nc3 Nf6 f4 Nc6 fxe5 Nxe5 d4 Ng6 e5": "Again with tempo: the f6 knight has to run back to g8.",
    "e4 e5 Nc3 Nf6 f4 Nc6 fxe5 Nxe5 d4 Ng6 e5 Ng8 Nf3 d6 Bc4": "Develop towards f7. You're clearly better.",
    "black: e4 c6": "The Caro-Kann: prepare ...d5 with solid pawn support. It's known for being very hard to crack.",
    "e4 c6 d4 d5": "Challenge e4 straight away. Thanks to ...c6 you can recapture on d5 with a pawn.",
    "e4 c6 d4 d5 e5": "The Advance: White grabs space and closes the centre.",
    "e4 c6 d4 d5 e5 Bf5": "Get your light-squared bishop out before ...e6 shuts it in. That's the big advantage over the French.",
    "e4 c6 d4 d5 e5 Bf5 Nf3 e6": "Now your pawn chain is solid, and the bishop is already outside it.",
    "e4 c6 d4 d5 exd5": "The Exchange: symmetrical pawns and a calmer game.",
    "e4 c6 d4 d5 exd5 cxd5": "Recapture with the pawn to keep a pawn in the centre.",
    "e4 c6 d4 d5 exd5 cxd5 Bd3 Nc6": "Develop with pressure on d4.",
    "e4 c6 d4 d5 Nc3": "The Classical main line.",
    "e4 c6 d4 d5 Nc3 dxe4": "Give up the centre to free your bishop.",
    "e4 c6 d4 d5 Nc3 dxe4 Nxe4 Bf5": "The classic Caro-Kann move, hitting the knight on e4.",
    "e4 c6 d4 d5 Nc3 dxe4 Nxe4 Bf5 Ng3 Bg6": "Keep the bishop on its diagonal.",
    "black: e4 c6 Nc3": "Two Knights: White develops quickly and keeps options open.",
    "e4 c6 d4 d5 exd5 cxd5 c4": "The Panov: White aims for active pieces and accepts an isolated d-pawn.",
    "e4 c6 d4 d5 exd5 cxd5 c4 Nf6": "Develop and add pressure on d5.",
    "e4 c6 d4 d5 exd5 cxd5 c4 Nf6 Nc3 e6": "Support d5 and open your bishop.",
    "e4 c6 d4 d5 exd5 cxd5 c4 Nf6 Nc3 e6 Nf3 Bb4": "Pin the knight that defends d5.",
    "black: e4 d6": "The Pirc: let White take the centre, then attack it with pieces and pawn breaks.",
    "black: e4 d6 d4 Nf6": "Hit e4 so White has to defend it.",
    "black: e4 d6 d4 Nf6 Nc3 g6": "Fianchetto: your bishop on g7 will aim at the centre.",
    "black: e4 d6 d4 Nf6 Nc3 g6 f4": "The Austrian Attack: the most aggressive try.",
    "e4 d6 d4 Nf6 Nc3 g6 f4 Bg7 Nf3 O-O Bd3 Nc6": "Pressure d4 and prepare ...e5.",
    "e4 d6 d4 Nf6 Nc3 g6 f4 Bg7 Nf3 O-O Bd3 Nc6 O-O e5": "Strike the centre.",
    "e4 d6 d4 Nf6 Nc3 g6 Be3": "The 150 Attack: Be3, Qd2 and Bh6 to swap off your g7 bishop and attack.",
    "e4 d6 d4 Nf6 Nc3 g6 Be3 c6": "Prepare ...b5 and play on the queenside.",
    "e4 d6 d4 Nf6 Nc3 g6 Be3 c6 Qd2 b5": "Expand on the queenside.",
    "e4 d6 d4 Nf6 Nc3 g6 Nf3": "The Classical: quiet development.",
    "e4 d6 d4 Nf6 Bd3": "White defends e4 with the bishop.",
    "e4 d6 d4 Nf6 Bd3 e5": "Strike back at once.",
    "e4 d6 d4 Nf6 Bd3 e5 c3 d5": "Open the centre while White's bishop is stuck on d3.",
    "e4 d6 d4 Nf6 Bd3 e5 c3 d5 dxe5 Nxe4": "Win back the pawn. It's equal and comfortable.",
    "e4 d6 d4 Nf6 Nc3 g6 Bc4": "The bishop eyes f7.",
    "e4 d6 d4 Nf6 Nc3 g6 Bc4 Bg7 Nf3 O-O O-O Nxe4": "The fork trick: after Nxe4, ...d5 forks bishop and knight.",
    "e4 d6 d4 Nf6 Nc3 g6 Bc4 Bg7 Nf3 O-O O-O Nxe4 Nxe4 d5": "The fork: you win the piece back.",
    "e4 e6": "The French: solid, but Black's light-squared bishop gets locked in.",
    # London System: 2…Nc6 with …Bg4
    "d4 d5 Bf4 Nc6": "Very common at this level: the knight eyes e5 and b4, but it blocks Black's c-pawn.",
    "d4 d5 Bf4 Nc6 e3": "Same setup as always. Your bishop is already outside the pawn chain.",
    "d4 d5 Bf4 Nc6 e3 Nf6 Nf3": "Develop and cover e5 so ...e5 is hard to play.",
    "d4 d5 Bf4 Nc6 e3 Nf6 Nf3 Bg4 Be2": "Breaks the pin calmly. Next come O-O, c3 and Nbd2, the usual London setup.",
    # London System: …e6 and …Bd6, castling
    "d4 d5 Bf4 Nf6 e3 e6 Nf3 Bd6": "Black offers to trade off your good bishop.",
    "d4 d5 Bf4 Nf6 e3 e6 Nf3 Bd6 Bg3": "Keep the bishop. If ...Bxg3, hxg3 opens the h-file for your rook.",
    "d4 d5 Bf4 Nf6 e3 e6 Nf3 Bd6 Bg3 O-O Nbd2": "Standard development. After ...c5 and c3 you're back in the main-line setup.",
    # London System: 2…e6 and …Bd6
    "d4 d5 Bf4 e6": "The most common setup at this level. Black wants ...Bd6 to challenge your bishop.",
    "d4 d5 Bf4 e6 e3 Bd6 Bg3": "Same answer as always: keep the bishop rather than trade on d6.",
    "d4 d5 Bf4 e6 e3 Bd6 Bg3 Bxg3 hxg3": "Take with the h-pawn so your rook gets the h-file.",
    # London System: Early …c5 with …Nf6 and …Qb6
    "d4 d5 Bf4 c5 e3 Nc6 c3 Nf6 Nf3": "Develop normally. If ...Qb6, b2 needs a defender.",
    "d4 d5 Bf4 c5 e3 Nc6 c3 Nf6 Nf3 Qb6 Qc2": "Defends b2, and on c2 the queen also eyes h7.",
    # London System: 1…Nf6 and …e6, …c5
    "d4 Nf6 Bf4 e6": "Black keeps it flexible.",
    "d4 Nf6 Bf4 e6 e3": "Your usual setup. After ...d5 you're in the main line.",
    # Vienna Gambit (2…Nf6 3.f4): Accepted: 4…Qe7
    "e4 e5 Nc3 Nf6 f4 exf4 e5 Qe7": "Pins your e5 pawn to the king and threatens to take it.",
    "e4 e5 Nc3 Nf6 f4 exf4 e5 Qe7 Qe2": "Block the pin. Now the knight must move, and Black's queen blocks their own bishop.",
    "e4 e5 Nc3 Nf6 f4 exf4 e5 Qe7 Qe2 Ng8 d4": "Take the centre. Black is already in trouble, about +3.",
    "e4 e5 Nc3 Nf6 f4 exf4 e5 Qe7 Qe2 Ng8 d4 d6 Nd5": "Hit the queen and threaten Nxc7+. Black's position is falling apart.",
    # Vienna Gambit (2…Nf6 3.f4): Declined: 3…d5 and 5…Bg4
    "e4 e5 Nc3 Nf6 f4 d5 fxe5 Nxe4 Nf3 Bg4": "The most common reply: pin your knight.",
    "e4 e5 Nc3 Nf6 f4 d5 fxe5 Nxe4 Nf3 Bg4 Qe2": "Attack the e4 knight and unpin at the same time.",
    "e4 e5 Nc3 Nf6 f4 d5 fxe5 Nxe4 Nf3 Bg4 Qe2 Nxc3 dxc3": "Take back towards the centre so your bishop and queen get open lines. About equal.",
    # Vienna Gambit (2…Nf6 3.f4): Declined: 3…d5 and 5…Nxc3
    "e4 e5 Nc3 Nf6 f4 d5 fxe5 Nxe4 Nf3 Nxc3": "Black trades knights straight away.",
    "e4 e5 Nc3 Nf6 f4 d5 fxe5 Nxe4 Nf3 Nxc3 dxc3": "Open lines for your bishop and queen. Stockfish rates bxc3 about the same.",
    "e4 e5 Nc3 Nf6 f4 d5 fxe5 Nxe4 Nf3 Nxc3 dxc3 Bg4 Be2": "Develop and break the pin, then castle.",
    # Vienna Gambit (2…Nf6 3.f4): Declined: 3…d6 and 4…Bg4
    "e4 e5 Nc3 Nf6 f4 d6 Nf3 Bg4": "Pin the knight that defends e5.",
    "e4 e5 Nc3 Nf6 f4 d6 Nf3 Bg4 h3": "Ask the bishop. Almost everyone takes on f3.",
    "e4 e5 Nc3 Nf6 f4 d6 Nf3 Bg4 h3 Bxf3 Qxf3": "You get the two bishops and pressure down the f-file.",
    # Vienna Gambit (2…Nf6 3.f4): Declined: 3…Nc6, knight back to c6
    "e4 e5 Nc3 Nf6 f4 Nc6 fxe5 Nxe5 d4 Nc6": "The most common retreat.",
    "e4 e5 Nc3 Nf6 f4 Nc6 fxe5 Nxe5 d4 Nc6 e5": "Kick the other knight too. Black's pieces are pushed back, about +2.3.",
    "e4 e5 Nc3 Nf6 f4 Nc6 fxe5 Nxe5 d4 Nc6 e5 Ng8 Nf3": "Develop. You have a big centre and Black has nothing out.",
    # Caro-Kann Defence: 2.Nf3 and 3.exd5
    "e4 c6 Nf3": "The most common second move at this level. Play ...d5 as usual.",
    "e4 c6 Nf3 d5 exd5 cxd5 d4 Nc6": "After 4.d4 this is the Exchange with Nf3. Develop and pressure d4.",
    "e4 c6 Nf3 d5 exd5 cxd5 d4 Nc6 Bb5 e6": "Support d5, then ...Nf6, ...Bd6 and castle.",
    # Caro-Kann Defence: 2.Nf3 and 3.e5, 5.Be2
    "e4 c6 Nf3 d5 e5 Bg4": "Pin the knight before playing ...e6.",
    "e4 c6 Nf3 d5 e5 Bg4 d4 e6": "A solid chain, with your bishop already outside it.",
    "e4 c6 Nf3 d5 e5 Bg4 d4 e6 Be2 c5": "Hit the base of White's chain.",
    # Caro-Kann Defence: Exchange, 4.Nf3
    "e4 c6 d4 d5 exd5 cxd5 Nf3 Nc6": "Pressure on d4, and ...Bg4 is coming.",
    "e4 c6 d4 d5 exd5 cxd5 Nf3 Nc6 Bb5 e6": "Support d5 and get ready to castle. Stockfish slightly prefers ...Qa5+, but this is simpler.",
    # Caro-Kann Defence: Exchange, 4.Nc3
    "e4 c6 d4 d5 exd5 cxd5 Nc3 Nc6": "Develop and hit d4.",
    "e4 c6 d4 d5 exd5 cxd5 Nc3 Nc6 Nf3 Bg4": "Pin the knight that defends d4.",
    # Caro-Kann Defence: Two Knights, 3.exd5
    "e4 c6 Nc3 d5 exd5": "The most common reply to 2...d5 here.",
    "e4 c6 Nc3 d5 exd5 cxd5 d4 Nc6": "Now it's the Exchange with Nc3. Develop and hit d4.",
    "e4 c6 Nc3 d5 exd5 cxd5 d4 Nc6 Nf3 Bg4": "Pin the knight that defends d4.",
    # Caro-Kann Defence: Exchange, 6.h3
    "e4 c6 d4 d5 exd5 cxd5 Bd3 Nc6 c3 Nf6 h3": "Stops ...Bg4.",
    "e4 c6 d4 d5 exd5 cxd5 Bd3 Nc6 c3 Nf6 h3 g6": "Fianchetto: your bishop on g7 will add pressure on d4.",
    "e4 c6 d4 d5 exd5 cxd5 Bd3 Nc6 c3 Nf6 h3 g6 Nf3 Bf5": "Trade off White's good bishop.",
    # Caro-Kann Defence: Advance, 4.Bd3
    "e4 c6 d4 d5 e5 Bf5 Bd3": "White offers a bishop trade.",
    "e4 c6 d4 d5 e5 Bf5 Bd3 Bxd3": "Take. Your bishop, a problem piece in many lines, is traded off.",
    "e4 c6 d4 d5 e5 Bf5 Bd3 Bxd3 Qxd3 e6": "A solid chain.",
    "e4 c6 d4 d5 e5 Bf5 Bd3 Bxd3 Qxd3 e6 Nf3 c5": "Hit the base of the chain, the classic plan.",
    "e4 c6 d4 d5 e5 Bf5 Bd3 Bxd3 Qxd3 e6 Nf3 c5 c3 Nc6": "Pile up on d4. ...Qb6 is next.",
    # King's Indian Defence: Sämisch, 7.d5
    "d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 f3 O-O Be3 c5 d5": "White closes the centre.",
    "d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 f3 O-O Be3 c5 d5 e6": "Hit the head of the pawn chain.",
    "d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 f3 O-O Be3 c5 d5 e6 Qd2 exd5": "Open the e-file. After cxd5, ...Re8, ...a6 and ...b5 are the plan.",
    # King's Indian Defence: Against the London, 5.Bd3
    "d4 Nf6 Bf4 g6 e3 Bg7 Nf3 O-O Bd3 d6 c3 Nh5": "White hasn't played h3, so the bishop has no retreat to h2. Chase it and win the bishop pair.",
}
NOTES_TO_CHECK = {
    "e4 e5 Nc3 Nc6 Bc4 Nf6 d3 Bc5 f4",
    "d4 d5 Bf4 Nf6 e3 Bf5 c4 e6 Nc3 Bb4 Qb3",
}


MOVE_NUMBER = re.compile(r"^\d+\.+")


def _sans(moves: str) -> list[str]:
    return [t for t in (MOVE_NUMBER.sub("", tok) for tok in moves.split()) if t]


def compile_line(opening: dict, line: dict) -> dict:
    """Replays a line into plies: the position before each move, the move, and on your moves the legal moves."""
    board = chess.Board()
    plies = []
    for index, san in enumerate(_sans(line["moves"])):
        try:
            move = board.parse_san(san)
        except ValueError as e:
            raise ValueError(f"{line['id']}: {san} is not legal at ply {index + 1}") from e
        mover = "white" if board.turn == chess.WHITE else "black"
        ply = {"san": board.san(move), "uci": move.uci(), "fen": board.fen(), "mover": mover,
               "label": f"{board.fullmove_number}{'.' if mover == 'white' else '…'}{board.san(move)}"}
        path = " ".join(_sans(line["moves"])[:index + 1])
        path = next((k for k in (f"{opening['colour']}: {path}", path) if k in NOTES), None)
        if path:
            ply["note"] = NOTES[path]
            ply["check"] = path in NOTES_TO_CHECK
        if mover == opening["colour"]:
            ply["legal"] = {m.uci(): board.san(m) for m in board.legal_moves}
            if index >= opening["tabiya"]:
                ply["key"] = position_key(board)
        plies.append(ply)
        board.push(move)
    text = " ".join(p["label"] if p["mover"] == "white" or i == 0 else p["san"] for i, p in enumerate(plies))
    return {"id": line["id"], "name": line["name"], "moves": text, "freq": line.get("freq"),
            "plies": plies, "end_fen": board.fen()}


def _preview(opening: dict, lines: list[dict]) -> str:
    shared = 0
    while all(shared < len(ln["plies"]) and ln["plies"][shared]["uci"] == lines[0]["plies"][shared]["uci"] for ln in lines):
        shared += 1
    plies = lines[0]["plies"]
    at = min(opening.get("preview", max(shared, 2)), len(plies))
    return plies[at]["fen"] if at < len(plies) else lines[0]["end_fen"]


@lru_cache(maxsize=1)
def repertoire() -> list[dict]:
    book = []
    for o in REPERTOIRE:
        lines = [compile_line(o, line) for line in sorted(o["lines"], key=lambda ln: -ln.get("freq", 0))]
        book.append({"id": o["id"], "name": o["name"], "colour": o["colour"], "style": o["style"].split(", "),
                     "preview": _preview(o, lines), "lines": lines})
    return book


def book_moves() -> dict[str, set[str]]:
    """Every move your repertoire plays from each of your positions, across all openings."""
    moves: dict[str, set[str]] = {}
    for o in repertoire():
        for ln in o["lines"]:
            for p in ln["plies"]:
                if "key" in p:
                    moves.setdefault(p["key"], set()).add(p["san"])
    return moves


STATS_SQL = """
SELECT position_key, game_id, san, win_loss FROM dashboard.player_moves
WHERE username = %(player)s AND mode = ANY(%(modes)s) AND colour = %(colour)s AND position_key = ANY(%(keys)s)"""


def stats(fetch) -> dict:
    """Your analysed games against the repertoire. ``fetch(colour, keys)`` returns player_moves rows for those positions."""
    positions: dict[str, dict] = {}
    for colour in ("white", "black"):
        keys = sorted({p["key"] for o in repertoire() if o["colour"] == colour for ln in o["lines"] for p in ln["plies"] if "key" in p})
        for row in fetch(colour, keys):
            pos = positions.setdefault(row["position_key"], {"games": set(), "moves": {}})
            pos["games"].add(row["game_id"])
            move = pos["moves"].setdefault(row["san"], {"games": set(), "loss": []})
            move["games"].add(row["game_id"])
            if row["win_loss"] is not None:
                move["loss"].append(float(row["win_loss"]))

    out_positions = {key: {"games": len(p["games"]), "moves": sorted(
        ({"san": san, "games": len(m["games"]), "avg_loss": round(sum(m["loss"]) / len(m["loss"]), 1) if m["loss"] else None}
         for san, m in p["moves"].items()), key=lambda m: -m["games"])} for key, p in positions.items()}

    book = book_moves()

    def slip(plies, book):
        """Your most common move off the line in these positions. Another opening's move from there is not a slip."""
        worst = None
        for p in plies:
            for san, m in positions[p["key"]]["moves"].items():
                if san not in book[p["key"]] and (worst is None or len(m["games"]) > worst["times"]):
                    worst = {"label": p["label"], "book": p["san"], "san": san, "times": len(m["games"])}
        return worst

    def games(plies):
        return len(set().union(*(positions[p["key"]]["games"] for p in plies)))

    lines, openings = {}, {}
    for o in repertoire():
        own = [[p for p in ln["plies"] if "key" in p] for ln in o["lines"]]
        # Your first choice in each line, and positions every line passes through, belong to the opening.
        common = set.intersection(*({p["key"] for p in plies} for plies in own))
        opening_level = {p["key"]: p for plies in own for i, p in enumerate(plies) if i == 0 or p["key"] in common}
        for ln, plies in zip(o["lines"], own):
            others = {p["key"] for other in own if other is not plies for p in other}
            reached = [p for p in plies if p["key"] in positions]
            # Games in the line are those reaching a position no other line has; slips count anywhere past the opening.
            lines[ln["id"]] = {"games": games([p for p in reached if p["key"] not in others]),
                               "deepest": reached[-1]["label"] if reached else None,
                               "slip": slip([p for p in reached if p["key"] not in opening_level], book)}
        # A game is in the opening once you've played its first move: it reached one of your later positions.
        later = {p["key"]: p for plies in own for p in plies[1:] if p["key"] in positions}
        openings[o["id"]] = {"games": games(later.values()),
                             "slip": slip([p for p in opening_level.values() if p["key"] in positions], book)}
    return {"positions": out_positions, "lines": lines, "openings": openings}
