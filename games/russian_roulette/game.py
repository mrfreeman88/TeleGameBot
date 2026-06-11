import random

from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup
)

from engine.base_game import BaseGame
from core.sessions import sessions


class RussianRouletteGame(BaseGame):


    async def start(self):

        self.session["game"] = "rr"

        self.session.update({

            "players": [],

            "alive_players": [],

            "player_names": {},

            "scores": {},

            "turn": None,

            "bullet_position": None,

            "current_chamber": 0,

            "state": "waiting"
        })

        return InlineKeyboardMarkup([

            [
                InlineKeyboardButton(
                    "✅ Join",
                    callback_data="rr_join"
                )
            ],

            [
                InlineKeyboardButton(
                    "🚪 Leave",
                    callback_data="rr_leave"
                )
            ]
        ])


    def get_status_text(self):

        text = "☠️ Russian Roulette\n\n"

        alive = self.session["alive_players"]

        names = self.session["player_names"]


        text += "🧍 Alive Players:\n\n"


        for player_id in alive:

            text += f"• {names[player_id]}\n"


        text += "\n"


        if self.session["state"] == "waiting":

            text += "⌛ Waiting for players..."

        elif self.session["state"] == "playing":

            turn_id = self.session["turn"]

            text += (
                f"🎯 Turn: "
                f"{names[turn_id]}"
            )

        elif self.session["state"] == "ended":

            text += "🏁 Match Ended"


        return text


    def trigger_keyboard(self):

        return InlineKeyboardMarkup([

            [
                InlineKeyboardButton(
                    "🔫 Pull Trigger",
                    callback_data="rr_trigger"
                )
            ]
        ])


    def setup_revolver(self):

        self.session["bullet_position"] = random.randint(0, 5)

        self.session["current_chamber"] = 0


    async def start_match(self, query):

        self.session["state"] = "playing"

        self.session["alive_players"] = (
            self.session["players"].copy()
        )

        self.session["turn"] = (
            self.session["alive_players"][0]
        )

        self.setup_revolver()

        await query.edit_message_text(
            self.get_status_text(),
            reply_markup=self.trigger_keyboard()
        )


    async def handle_action(self, update, context):

        query = update.callback_query

        await query.answer()

        data = query.data

        user = query.from_user


        # 🎮 MENU START
        if data == "menu_rr":

            chat_id = query.message.chat.id

            sessions[chat_id] = {}

            self.session = sessions[chat_id]

            keyboard = await self.start()

            await query.edit_message_text(
                "☠️ Russian Roulette Lobby",
                reply_markup=keyboard
            )

            return


        # ✅ JOIN
        if data == "rr_join":

            if user.id in self.session["players"]:
                return

            if len(self.session["players"]) >= 6:

                await query.answer(
                    "Game is full",
                    show_alert=True
                )

                return


            self.session["players"].append(user.id)

            self.session["player_names"][user.id] = user.first_name


            if user.id not in self.session["scores"]:

                self.session["scores"][user.id] = 0


            # 🚀 AUTO START
            if len(self.session["players"]) >= 2:

                await self.start_match(query)

            else:

                await query.edit_message_text(
                    self.get_status_text(),
                    reply_markup=InlineKeyboardMarkup([[
                            InlineKeyboardButton(
                                "🚪 Leave",
                                callback_data="rr_leave"
                            )
                        ]
                    ])
                )

            return


        # 🚪 LEAVE
        if data == "rr_leave":

            if user.id in self.session["players"]:

                self.session["players"].remove(user.id)

                self.session["player_names"].pop(user.id, None)

                self.session["scores"].pop(user.id, None)

            await query.edit_message_text(
                "🚪 Left Russian Roulette"
            )

            return


        # 🔫 TRIGGER
        if data == "rr_trigger":

            if self.session["state"] != "playing":
                return


            if self.session["turn"] != user.id:
                return


            alive = self.session["alive_players"]


            # 💥 DEAD
            if (
                self.session["current_chamber"] ==
                self.session["bullet_position"]
            ):

                alive.remove(user.id)

                dead_name = (
                    self.session["player_names"][user.id]
                )


                # 🏆 WINNER
                if len(alive) == 1:

                    winner_id = alive[0]

                    self.session["scores"][winner_id] += 1

                    winner_name = (
                        self.session["player_names"][winner_id]
                    )

                    self.session["state"] = "ended"

                    await query.edit_message_text(

                        f"💥 BANG!\n"
                        f"☠️ {dead_name} died\n\n"

                        f"🏆 Winner: {winner_name}",

                        reply_markup=InlineKeyboardMarkup([

                            [
                                InlineKeyboardButton(
                                    "🔄 Rematch",
                                    callback_data="rr_rematch"
                                )
                            ]
                        ])
                    )

                    return


                # 🔄 NEXT PLAYER AFTER DEATH
                next_index = (
                    alive.index(alive[0])
                )

                self.session["turn"] = alive[next_index]

                self.setup_revolver()

                await query.edit_message_text(

                    f"💥 BANG!\n"
                    f"☠️ {dead_name} died\n\n"
                    f"{self.get_status_text()}",

                    reply_markup=self.trigger_keyboard()
                )

                return


            # 😮 SAFE
            else:

                self.session["current_chamber"] += 1

                current_index = alive.index(user.id)

                next_index = (
                    (current_index + 1) % len(alive)
                )

                self.session["turn"] = alive[next_index]

                await query.edit_message_text(

                    f"😮 Click...\n\n"
                    f"{self.get_status_text()}",

                    reply_markup=self.trigger_keyboard()
                )

                return


        # 🔄 REMATCH
        if data == "rr_rematch":

            self.session["alive_players"] = (
                self.session["players"].copy()
            )

            self.session["state"] = "playing"

            self.session["turn"] = (
                self.session["alive_players"][0]
            )

            self.setup_revolver()

            await query.edit_message_text(
                self.get_status_text(),
                reply_markup=self.trigger_keyboard()
            )