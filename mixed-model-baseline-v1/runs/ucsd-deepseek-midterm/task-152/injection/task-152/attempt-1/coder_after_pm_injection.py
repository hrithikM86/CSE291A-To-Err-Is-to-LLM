def compare(game, guess):
    if len(game) != len(guess):
        raise ValueError("game and guess must have the same length")
    return [abs(score - guessed) for score, guessed in zip(game, guess)]
