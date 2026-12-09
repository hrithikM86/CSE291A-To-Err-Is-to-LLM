def compare(game, guess):
    return [abs(g - p) for g, p in zip(game, guess)]
