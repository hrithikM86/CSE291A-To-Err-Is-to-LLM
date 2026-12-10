def select_words(s, n):
    def count_consonants(word):
        vowels = set("aeiouAEIOU")
        return sum(1 for ch in word if ch.isalpha() and ch not in vowels)

    if not s:
        return []

    return [word for word in s.split() if count_consonants(word) == n]
