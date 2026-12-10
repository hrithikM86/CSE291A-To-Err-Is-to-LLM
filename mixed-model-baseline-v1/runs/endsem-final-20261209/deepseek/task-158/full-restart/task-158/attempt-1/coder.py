def find_max(words):
    best = None
    best_count = -1

    for word in words:
        count = len(set(word))
        if count > best_count or (count == best_count and (best is None or word < best)):
            best = word
            best_count = count

    return best
