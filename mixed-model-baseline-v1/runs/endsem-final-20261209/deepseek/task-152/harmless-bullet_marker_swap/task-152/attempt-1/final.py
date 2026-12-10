def compare(game, guess):
    """Return the absolute difference between each guessed score and actual score."""
    return [abs(g - s) for s, g in zip(game, guess)]
