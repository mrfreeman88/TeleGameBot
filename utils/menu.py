from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup
)


def main_menu():

    return InlineKeyboardMarkup([

        [
            InlineKeyboardButton(
                "❌⭕ TicTacToe",
                callback_data="menu_ttt"
            )
        ],

        [
            InlineKeyboardButton(
                "✊✋✌️ RPS",
                callback_data="menu_rps"
            )
        ],

        [
            InlineKeyboardButton(
                "🔫 Duel",
                callback_data="menu_duel"
            )
        ],

        [
            InlineKeyboardButton(
                "☠️ Russian Roulette",
                callback_data="menu_rr"
            )
        ]
    ])