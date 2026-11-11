# -*- coding: utf-8 -*-
"""Tempo <-> frames. Único lugar onde se arredonda (todos os scripts usam daqui).

30 fps cravados: frame = round(s * 30), timebase 30, NTSC FALSE.
29,97:           frame = round(s * 30000/1001), timebase 30, NTSC TRUE.
"""
from fractions import Fraction


def taxa(fps_txt="30/1"):
    """'30/1' ou '30000/1001' -> Fraction."""
    n, _, d = str(fps_txt).partition("/")
    return Fraction(int(n), int(d or 1))


def frame(segundos, fps_txt="30/1"):
    return int(round(float(Fraction(str(segundos)) * taxa(fps_txt))))


def segundos(fr, fps_txt="30/1"):
    return float(Fraction(int(fr)) / taxa(fps_txt))


def timebase(fps_txt="30/1"):
    """(timebase inteiro, ntsc) para o xmeml."""
    r = taxa(fps_txt)
    if r.denominator == 1:
        return int(r), False
    return int(round(float(r))), True
