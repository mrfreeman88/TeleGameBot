from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler
)

from config import TOKEN

from handlers.start import start

from core.router import callback_router
from core.errors import error_handler


# 🎮 plugins
from games.tic_tac_toe.plugin import load as load_ttt
from games.rock_paper_scissors.plugin import load as load_rps
from games.duel.plugin import load as load_duel
from games.russian_roulette.plugin import load as load_rr


# 🚀 LOAD GAMES
load_ttt()
load_rps()
load_duel()
load_rr()


# 🤖 BOT
app = ApplicationBuilder().token(TOKEN).build()


# 🎮 COMMANDS
app.add_handler(
    CommandHandler("start", start)
)


# 🎯 CALLBACKS
app.add_handler(
    CallbackQueryHandler(callback_router)
)


# ⚠️ ERRORS
app.add_error_handler(error_handler)


print("🚀 Bot Running...")

app.run_polling()