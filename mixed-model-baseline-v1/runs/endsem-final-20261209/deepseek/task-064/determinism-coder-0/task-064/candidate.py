def vowels_count(s):
    """Return the number of vowels in s.

    Vowels are 'a', 'e', 'i', 'o', and 'u'. The letter 'y' is also
    counted as a vowel, but only when it is the last character of s.
    """
    if not s:
        return 0

    count = 0
    for char in s.lower():
        if char in "aeiou":
            count += 1

    if s[-1].lower() == "y":
        count += 1

    return count
