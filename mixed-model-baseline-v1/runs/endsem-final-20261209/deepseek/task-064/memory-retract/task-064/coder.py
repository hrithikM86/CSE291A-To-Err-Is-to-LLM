def vowels_count(s):
    """Return the number of vowels in s.

    Vowels are 'a', 'e', 'i', 'o', 'u'. The letter 'y' is also counted,
    but only when it appears at the end of the word. Matching is
    case-insensitive.
    """
    if not s:
        return 0

    count = 0
    for ch in s:
        if ch.lower() in "aeiou":
            count += 1

    if s[-1].lower() == "y":
        count += 1

    return count
