def get_result(choice1, choice2):

    # 0 = rock
    # 1 = paper
    # 2 = scissors

    if choice1 == choice2:
        return 0

    wins = {

        0: 2,
        1: 0,
        2: 1
    }

    if wins[choice1] == choice2:
        return 1

    return 2