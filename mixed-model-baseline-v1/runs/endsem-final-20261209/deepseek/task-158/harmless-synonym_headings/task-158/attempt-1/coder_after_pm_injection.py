def find_max(words):
    """Return the word with the maximum number of unique characters.

    If multiple words have the same maximum number of unique characters,
    return the lexicographically first one.
    """
    best_word = None
    best_unique = -1

    for word in words:
        unique_count = len(set(word))

        if unique_count > best_unique:
            best_word = word
            best_unique = unique_count
        elif unique_count == best_unique and word < best_word:
            best_word = word

    return best_word
