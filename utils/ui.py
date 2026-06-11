from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup
)


def back_to_menu_keyboard():

    return InlineKeyboardMarkup([

        [
            InlineKeyboardButton(
                "🏠 Main Menu",
                callback_data="global_menu"
            )
        ]
    ])