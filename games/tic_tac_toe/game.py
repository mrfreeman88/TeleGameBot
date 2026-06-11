from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup
)

from engine.base_game import BaseGame
from core.sessions import sessions

from games.tic_tac_toe.logic import check_winner


class TicTacToeGame(BaseGame):


    async def start(self):

        self.session["game"] = "ttt"

        self.session.update({

            "board": [None] * 9,

            "players": [],

            "player_names": {},

            "symbols": {},

            "scores": {},

            "turn": None,

            "state": "waiting"
        })

        return InlineKeyboardMarkup([

            [
                InlineKeyboardButton(
                    "✅ Join",
                    callback_data="ttt_join"
                )
            ],

            [
                InlineKeyboardButton(
                    "🚪 Leave",
                    callback_data="ttt_leave"
                )
            ]
        ])


    def create_board(self):

        keyboard = []

        board = self.session["board"]

        for row in range(3):

            buttons = []

            for col in range(3):

                index = row * 3 + col

                value = board[index]

                text = value if value else "⬜"

                buttons.append(

                    InlineKeyboardButton(
                        text=text,
                        callback_data=f"ttt_{index}"
                    )
                )

            keyboard.append(buttons)

        return InlineKeyboardMarkup(keyboard)


    def get_status_text(self):

        text = "❌⭕ TicTacToe\n\n"

        players = self.session["players"]

        symbols = self.session["symbols"]

        scores = self.session["scores"]

        player_names = self.session["player_names"]


        for player_id in players:

            text += (
                f"{symbols[player_id]} "
                f"{player_names[player_id]} "
                f"| Score: {scores[player_id]}\n"
            )


        text += "\n"


        if self.session["state"] == "waiting":

            text += "⌛ Waiting for players..."

        elif self.session["state"] == "playing":

            turn_id = self.session["turn"]

            text += (
                f"🎯 Turn: "
                f"{player_names[turn_id]}"
            )

        elif self.session["state"] == "ended":

            text += "🏁 Match Ended"

        return text


    async def handle_action(self, update, context):

        query = update.callback_query

        await query.answer()

        data = query.data

        user = query.from_user


        # 🎮 MENU START
        if data == "menu_ttt":

            chat_id = query.message.chat.id

            sessions[chat_id] = {}

            self.session = sessions[chat_id]

            keyboard = await self.start()

            await query.edit_message_text(
                "❌⭕ TicTacToe Lobby",
                reply_markup=keyboard
            )

            return


        # ✅ JOIN
        if data == "ttt_join":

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


            if len(self.session["players"]) == 1:

                self.session["symbols"][user.id] = "❌"

            else:

                self.session["symbols"][user.id] = "⭕"


            if user.id not in self.session["scores"]:

                self.session["scores"][user.id] = 0


            # 🚀 START GAME
            if len(self.session["players"]) == 2:

                self.session["state"] = "playing"

                self.session["turn"] = (
                    self.session["players"][0])
                
                await query.edit_message_text(
                    self.get_status_text(),
                    reply_markup=self.create_board()
                )

            else:

                await query.edit_message_text(
                    self.get_status_text(),
                    reply_markup=InlineKeyboardMarkup([
                        [
                            InlineKeyboardButton(
                                "🚪 Leave",
                                callback_data="ttt_leave"
                            )
                        ]
                    ])
                )

            return


        # 🚪 LEAVE
        if data == "ttt_leave":

            if user.id in self.session["players"]:

                self.session["players"].remove(user.id)

                self.session["symbols"].pop(user.id, None)

                self.session["scores"].pop(user.id, None)

                self.session["player_names"].pop(user.id, None)

            self.session["state"] = "waiting"

            await query.edit_message_text(
                "🚪 Left TicTacToe"
            )

            return


        # 🎯 GAME MOVE
        if data.startswith("ttt_"):

            if self.session["state"] != "playing":
                return

            if self.session["turn"] != user.id:
                return


            index = int(data.split("_")[1])

            board = self.session["board"]


            if board[index] is not None:
                return


            symbol = self.session["symbols"][user.id]

            board[index] = symbol


            winner = check_winner(board)


            # 🏆 WIN
            if winner:

                self.session["state"] = "ended"

                self.session["scores"][user.id] += 1

                winner_name = (
                    self.session["player_names"][user.id]
                )

                await query.edit_message_text(

                    f"🏆 Winner: {winner_name}\n\n"
                    f"Score: {self.session['scores'][user.id]}",

                    reply_markup=InlineKeyboardMarkup([

                        [
                            InlineKeyboardButton(
                                "🔄 Rematch",
                                callback_data="ttt_rematch"
                            )
                        ]
                    ])
                )

                return


            # 🤝 DRAW
            if all(cell is not None for cell in board):

                self.session["state"] = "ended"

                await query.edit_message_text(

                    "🤝 Draw!",

                    reply_markup=InlineKeyboardMarkup([

                        [
                            InlineKeyboardButton(
                                "🔄 Rematch",
                                callback_data="ttt_rematch"
                            )
                        ]
                    ])
                )

                return


            # 🔄 SWITCH TURN
            players = self.session["players"]

            current_index = players.index(user.id)

            next_index = (current_index + 1) % 2

            self.session["turn"] = players[next_index]


            await query.edit_message_text(
                self.get_status_text(),
                reply_markup=self.create_board()
            )

            return


        # 🔄 REMATCH
        if data == "ttt_rematch":

            self.session["board"] = [None] * 9

            self.session["state"] = "playing"

            self.session["turn"] = (
                self.session["players"][0]
            )

            await query.edit_message_text(
                self.get_status_text(),
                reply_markup=self.create_board()
            )