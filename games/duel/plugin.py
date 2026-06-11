from core.registry import register_game
from games.duel.game import DuelGame


def load():

    register_game(
        "duel",
        DuelGame
    )