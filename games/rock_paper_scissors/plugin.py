from core.registry import register_game
from games.rock_paper_scissors.game import RPSGame


def load():

    register_game(
        "rps",
        RPSGame
    )