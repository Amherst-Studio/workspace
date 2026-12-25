"""Saltbox: two storeys in front, the long back slope down to one, a centre chimney on old ones."""
from compile import style_module


def design(b, rng):
    return style_module('colonial').design(b, rng, 'saltbox')
