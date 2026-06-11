from utils.menu import main_menu


async def start(update, context):

    text = (

        "🎮 Telegram Mini Game Platform\n\n"

        "Select a game:"
    )

    await update.message.reply_text(
        text,
        reply_markup=main_menu()
    )