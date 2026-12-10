def vowels_count(s):
    if not s:
        return 0

    count = 0
    for char in s:
        if char.lower() in "aeiou":
            count += 1

    if s[-1].lower() == "y":
        count += 1

    return count
