from core.registry import register_game
from games.russian_roulette.game import RussianRouletteGame


def load():

    register_game(
        "rr",
        RussianRouletteGame
    )