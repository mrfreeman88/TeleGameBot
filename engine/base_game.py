class BaseGame:

    def __init__(self, chat_id, session):

        self.chat_id = chat_id
        self.session = session

    async def start(self):
        raise NotImplementedError

    async def handle_action(self, update, context):
        raise NotImplementedError