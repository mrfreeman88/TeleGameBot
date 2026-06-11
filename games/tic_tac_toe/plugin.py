from core.registry import register_game
from games.tic_tac_toe.game import TicTacToeGame

def load():
    register_game(
        "ttt",
        TicTacToeGame
    )