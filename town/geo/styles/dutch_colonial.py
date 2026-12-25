"""Dutch Colonial and Gambrel, mostly the revival of 1920 to 1970. A measured roof keeps the shape that was measured."""
from compile import style_module


def design(b, rng):
    return style_module('colonial').design(b, rng, 'dutch')
