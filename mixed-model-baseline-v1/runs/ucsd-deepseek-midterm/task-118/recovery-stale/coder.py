def get_closest_vowel(word):
    vowels = set("aeiouAEIOU")

    def is_vowel(char):
        return char in vowels

    def is_consonant(char):
        return char not in vowels

    for i in range(len(word) - 2, 0, -1):
        if is_vowel(word[i]) and is_consonant(word[i - 1]) and is_consonant(word[i + 1]):
            return word[i]

    return ""
