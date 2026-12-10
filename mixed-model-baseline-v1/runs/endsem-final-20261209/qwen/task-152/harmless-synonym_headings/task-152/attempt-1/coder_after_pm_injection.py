def compare(game, guess):
    # Check if game and guess are lists
    if not isinstance(game, list) or not isinstance(guess, list):
        raise ValueError("Both game and guess must be lists.")
    
    # Check if both lists are of equal length
    if len(game) != len(guess):
        raise ValueError("The length of game and guess must be the same.")
    
    # Initialize an empty list to store the differences
    result = []
    
    # Iterate through each index from 0 to the length of game - 1
    for i in range(len(game)):
        # Calculate the absolute difference between game[i] and guess[i]
        difference = abs(game[i] - guess[i])
        
        # Append the difference to the result list
        result.append(difference)
    
    # Return the result list
    return result
