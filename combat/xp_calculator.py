def experience_to_next(base, level):
    return int(base * (1.15 ** (level - 1)))


def exp_for_next_level(current_exp_to_next):
    return int(current_exp_to_next * 1.15)
