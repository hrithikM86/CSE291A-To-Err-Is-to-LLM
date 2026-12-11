def same_chars(s0: str, s1: str) -> bool:
    # Lowercase both strings and remove spaces
    s0 = s0.replace(" ", "").lower()
    s1 = s1.replace(" ", "").lower()

    # Check if the lengths of the processed strings are different
    if len(s0) != len(s1):
        return False

    # Count the frequency of each character in both strings
    from collections import Counter
    counter_s0 = Counter(s0)
    counter_s1 = Counter(s1)

    # Compare the character frequency counts
    return counter_s0 == counter_s1
