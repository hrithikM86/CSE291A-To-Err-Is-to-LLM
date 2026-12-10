def vowels_count(s):
    """Return the number of vowels in s.

    Vowels are 'a', 'e', 'i', 'o', and 'u'. The letter 'y' is also
    counted as a vowel only when it is the final character of s.
    """
    count = 0
    for ch in s:
        if ch.lower() in "aeiou":
            count += 1

    if s and s[-1].lower() == "y":
        count += 1

    return count
