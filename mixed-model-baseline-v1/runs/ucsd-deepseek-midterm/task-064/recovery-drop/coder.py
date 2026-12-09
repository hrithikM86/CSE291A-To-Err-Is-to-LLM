def vowels_count(s):
    """Return the number of vowels in s.

    Vowels are a, e, i, o, u, case-insensitively. The letter y is also
    counted as a vowel only when it is the final character of the word.
    """
    count = sum(1 for ch in s.lower() if ch in "aeiou")
    if s and s[-1].lower() == "y":
        count += 1
    return count
