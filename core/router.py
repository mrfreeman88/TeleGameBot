from core.sessions import sessions
from core.registry import get_game

from utils.menu import main_menu


async def callback_router(update, context):

    query = update.callback_query

    await query.answer()

    data = query.data

    chat_id = query.message.chat.id


    # 🏠 GLOBAL MENU
    if data == "global_menu":

        await query.edit_message_text(
            "🎮 Main Menu",
            reply_markup=main_menu()
        )

        return


    # 🎮 MENU ROUTES
    if data.startswith("menu_"):

        game_name = data.split("_")[1]

        session = {}

        sessions[chat_id] = session

        GameClass = get_game(game_name)

        if not GameClass:
            return

        game = GameClass(chat_id, session)

        await game.handle_action(update, context)

        return


    # 🎯 EXISTING GAME SESSION
    session = sessions.get(chat_id)

    if not session:
        return


    game_name = session.get("game")

    if not game_name:
        return


    GameClass = get_game(game_name)

    if not GameClass:
        return


    try:

        game = GameClass(chat_id, session)

        await game.handle_action(update, context)

    except Exception as e:

        print(f"\nRouter Error: {e}\n")