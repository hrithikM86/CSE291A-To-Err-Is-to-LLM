def get_closest_vowel(word: str) -> str:
    def is_vowel(char):
        return char.lower() in "aeiou"

    def is_consonant(char):
        return char.isalpha() and not is_vowel(char)

    n = len(word)
    if n < 3:
        return ""

    closest_vowel = ""
    for i in range(n-2, 0, -1):
        if is_vowel(word[i]) and is_consonant(word[i+1]):
            closest_vowel = word[i]
            break

    return closest_vowel
