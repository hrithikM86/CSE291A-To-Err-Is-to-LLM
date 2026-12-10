def vowels_count(s):
    count = sum(1 for ch in s.lower() if ch in "aeiou")
    if s and s[-1].lower() == "y":
        count += 1
    return count
