import asyncio
import random

from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup
)

from engine.base_game import BaseGame
from core.sessions import sessions


class DuelGame(BaseGame):


    async def start(self):

        self.session["game"] = "duel"

        self.session.update({

            "players": [],

            "player_names": {},

            "scores": {},

            "state": "waiting",

            "fire_enabled": False,

            "message_id": None
        })

        return InlineKeyboardMarkup([

            [
                InlineKeyboardButton(
                    "✅ Join",
                    callback_data="duel_join"
                )
            ],

            [
                InlineKeyboardButton(
                    "🚪 Leave",
                    callback_data="duel_leave"
                )
            ]
        ])


    def get_status_text(self):

        text = "🔫 Duel\n\n"

        players = self.session["players"]

        scores = self.session["scores"]

        names = self.session["player_names"]


        for player_id in players:

            text += (
                f"{names[player_id]} "
                f"| Score: {scores[player_id]}\n"
            )


        text += "\n"


        if self.session["state"] == "waiting":

            text += "⌛ Waiting for players..."

        elif self.session["state"] == "countdown":

            text += "⏳ Get Ready..."

        elif self.session["state"] == "fire":

            text += "🔥 FIRE NOW!"

        elif self.session["state"] == "ended":

            text += "🏁 Match Ended"


        return text


    def fire_keyboard(self):

        return InlineKeyboardMarkup([

            [
                InlineKeyboardButton(
                    "🔥 FIRE",
                    callback_data="duel_fire"
                )
            ]
        ])


    async def start_countdown(self, query):

        self.session["state"] = "countdown"

        await query.edit_message_text(
            self.get_status_text()
        )

        wait_time = random.randint(3, 8)

        await asyncio.sleep(wait_time)

        self.session["state"] = "fire"

        self.session["fire_enabled"] = True

        await query.message.edit_text(
            self.get_status_text(),
            reply_markup=self.fire_keyboard()
        )


    async def handle_action(self, update, context):

        query = update.callback_query

        await query.answer()

        data = query.data

        user = query.from_user


        # 🎮 MENU START
        if data == "menu_duel":

            chat_id = query.message.chat.id

            sessions[chat_id] = {}

            self.session = sessions[chat_id]

            keyboard = await self.start()

            await query.edit_message_text(
                "🔫 Duel Lobby",
                reply_markup=keyboard
            )

            return


        # ✅ JOIN
        if data == "duel_join":

            if user.id in self.session["players"]:
                return

            if len(self.session["players"]) >= 2:

                await query.answer(
                    "Game is full",
                    show_alert=True
                )

                return


            self.session["players"].append(user.id)

            self.session["player_names"][user.id] = user.first_name


            if user.id not in self.session["scores"]:

                self.session["scores"][user.id] = 0


            # 🚀 START MATCH
            if len(self.session["players"]) == 2:

                await self.start_countdown(query)

            else:

                await query.edit_message_text(
                    self.get_status_text(),
                    reply_markup=InlineKeyboardMarkup([

                        [
                            InlineKeyboardButton(
                                "🚪 Leave",
                                callback_data="duel_leave"
                            )
                        ]
                    ])
                )

            return

            # 🚪 LEAVE
        if data == "duel_leave":

            if user.id in self.session["players"]:

                self.session["players"].remove(user.id)

                self.session["player_names"].pop(user.id, None)

                self.session["scores"].pop(user.id, None)

            self.session["state"] = "waiting"

            await query.edit_message_text(
                "🚪 Left Duel"
            )

            return


        # 🔥 FIRE
        if data == "duel_fire":

            if self.session["state"] != "fire":
                return


            if not self.session["fire_enabled"]:
                return


            self.session["fire_enabled"] = False

            self.session["state"] = "ended"

            self.session["scores"][user.id] += 1


            winner = (
                self.session["player_names"][user.id]
            )


            await query.edit_message_text(

                f"🏆 {winner} fired first!\n\n"
                f"⚡ Fastest Gun In The Chat",

                reply_markup=InlineKeyboardMarkup([

                    [
                        InlineKeyboardButton(
                            "🔄 Rematch",
                            callback_data="duel_rematch"
                        )
                    ]
                ])
            )

            return


        # 🔄 REMATCH
        if data == "duel_rematch":

            self.session["fire_enabled"] = False

            self.session["state"] = "countdown"

            await self.start_countdown(query)