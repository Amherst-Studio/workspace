"""Georgian and Federal colonial: the five-bay block under a hip roof, two end chimneys, deep eaves and a water table."""
from compile import style_module


def design(b, rng):
    return style_module('colonial').design(b, rng, 'georgian')
