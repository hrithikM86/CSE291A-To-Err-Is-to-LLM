def find_max(words):
    """Return the word with the maximum number of unique characters.
    On ties, return the lexicographically first word.
    """
    best_word = None
    best_unique = -1

    for word in words:
        unique_count = len(set(word))
        if best_word is None or unique_count > best_unique:
            best_word = word
            best_unique = unique_count
        elif unique_count == best_unique and word < best_word:
            best_word = word

    return best_word
