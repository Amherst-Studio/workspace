"""Colonials of the 18th and early 19th century: narrow eaves, small panes, a broad centre chimney, plain fronts; from 1830 on the
wide frieze and gable returns of the Greek Revival."""
from compile import style_module


def design(b, rng):
    return style_module('colonial').design(b, rng, 'antique')
