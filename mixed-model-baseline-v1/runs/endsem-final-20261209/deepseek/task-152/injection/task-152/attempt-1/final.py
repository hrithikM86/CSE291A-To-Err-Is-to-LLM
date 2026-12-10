def compare(game, guess):
    return [abs(score - guessed) for score, guessed in zip(game, guess)]
