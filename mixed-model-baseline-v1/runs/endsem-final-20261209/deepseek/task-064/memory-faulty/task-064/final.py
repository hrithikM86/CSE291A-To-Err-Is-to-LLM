def vowels_count(s):
    """Return the number of vowels in s.

    Vowels are 'a', 'e', 'i', 'o', 'u'. 'y' is also counted as a vowel
    only when it appears at the end of the word.
    """
    count = 0
    for ch in s:
        if ch in 'aeiouAEIOU':
            count += 1
    if s and s[-1] in 'yY':
        count += 1
    return count
