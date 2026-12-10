def compare(game, guess):
    if not isinstance(game, list) or not isinstance(guess, list):
        raise ValueError("Both game and guess must be lists.")
    if len(game) != len(guess):
        raise ValueError("Both lists must be of equal length.")
    
    result = []
    for i in range(len(game)):
        diff = game[i] - guess[i]
        result.append(abs(diff) if diff != 0 else 0)
    
    return result
