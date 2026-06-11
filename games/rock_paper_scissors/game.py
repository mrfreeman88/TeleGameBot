from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup
)

from engine.base_game import BaseGame
from core.sessions import sessions

from games.rock_paper_scissors.logic import get_result


class RPSGame(BaseGame):


    async def start(self):

        self.session["game"] = "rps"

        self.session.update({

            "players": [],

            "player_names": {},

            "scores": {},

            "choices": {},

            "state": "waiting"
        })

        return InlineKeyboardMarkup([

            [
                InlineKeyboardButton(
                    "✅ Join",
                    callback_data="rps_join"
                )
            ],

            [
                InlineKeyboardButton(
                    "🚪 Leave",
                    callback_data="rps_leave"
                )
            ]
        ])


    def get_status_text(self):

        text = "✊✋✌️ Rock Paper Scissors\n\n"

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

        elif self.session["state"] == "playing":

            text += "🎯 Choose your move"

        elif self.session["state"] == "ended":

            text += "🏁 Match Ended"

        return text


    def choice_keyboard(self):

        return InlineKeyboardMarkup([

            [

                InlineKeyboardButton(
                    "✊",
                    callback_data="rps_0"
                ),

                InlineKeyboardButton(
                    "✋",
                    callback_data="rps_1"
                ),

                InlineKeyboardButton(
                    "✌️",
                    callback_data="rps_2"
                )
            ]
        ])


    async def handle_action(self, update, context):

        query = update.callback_query

        await query.answer()

        data = query.data

        user = query.from_user


        # 🎮 MENU START
        if data == "menu_rps":

            chat_id = query.message.chat.id

            sessions[chat_id] = {}

            self.session = sessions[chat_id]

            keyboard = await self.start()

            await query.edit_message_text(
                "✊✋✌️ RPS Lobby",
                reply_markup=keyboard
            )

            return


        # ✅ JOIN
        if data == "rps_join":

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


            # 🚀 START GAME
            if len(self.session["players"]) == 2:

                self.session["state"] = "playing"

                await query.edit_message_text(
                    self.get_status_text(),
                    reply_markup=self.choice_keyboard()
                )

            else:

                await query.edit_message_text(
                    self.get_status_text(),
                    reply_markup=InlineKeyboardMarkup([

                        [
                            InlineKeyboardButton(
                                "🚪 Leave",
                                callback_data="rps_leave"
                            )
                        ]
                    ])
                )

            return


        # 🚪 LEAVE
        if data == "rps_leave":

            if user.id in self.session["players"]:

                self.session["players"].remove(user.id)
                
                self.session["player_names"].pop(user.id, None)

                self.session["scores"].pop(user.id, None)

            self.session["state"] = "waiting"

            await query.edit_message_text(
                "🚪 Left RPS"
            )

            return


        # 🎯 CHOICE
        if data.startswith("rps_"):

            if self.session["state"] != "playing":
                return


            choice = int(data.split("_")[1])

            self.session["choices"][user.id] = choice


            # ⌛ WAIT OTHER PLAYER
            if len(self.session["choices"]) < 2:

                await query.answer(
                    "Choice locked"
                )

                return


            players = self.session["players"]

            p1 = players[0]
            p2 = players[1]

            c1 = self.session["choices"][p1]
            c2 = self.session["choices"][p2]


            result = get_result(c1, c2)


            icons = {

                0: "✊",
                1: "✋",
                2: "✌️"
            }


            text = (
                f"{self.session['player_names'][p1]} "
                f"{icons[c1]}\n\n"

                f"{self.session['player_names'][p2]} "
                f"{icons[c2]}\n\n"
            )


            # 🤝 DRAW
            if result == 0:

                text += "🤝 Draw"


            # 🏆 P1 WIN
            elif result == 1:

                self.session["scores"][p1] += 1

                text += (
                    f"🏆 Winner: "
                    f"{self.session['player_names'][p1]}"
                )


            # 🏆 P2 WIN
            else:

                self.session["scores"][p2] += 1

                text += (
                    f"🏆 Winner: "
                    f"{self.session['player_names'][p2]}"
                )


            self.session["state"] = "ended"


            await query.edit_message_text(

                text,

                reply_markup=InlineKeyboardMarkup([

                    [
                        InlineKeyboardButton(
                            "🔄 Rematch",
                            callback_data="rps_rematch"
                        )
                    ]
                ])
            )

            return


        # 🔄 REMATCH
        if data == "rps_rematch":

            self.session["choices"] = {}

            self.session["state"] = "playing"

            await query.edit_message_text(
                self.get_status_text(),
                reply_markup=self.choice_keyboard()
            )