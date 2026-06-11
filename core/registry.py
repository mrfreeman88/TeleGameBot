games_registry = {}

def register_game(name, game_class):
    games_registry[name] = game_class

def get_game(name):
    return games_registry.get(name)