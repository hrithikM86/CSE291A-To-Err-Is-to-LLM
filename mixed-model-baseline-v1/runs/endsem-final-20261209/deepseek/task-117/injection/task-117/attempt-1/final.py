def count_consonants(word):
    consonants = "bcdfghjklmnpqrstvwxyzBCDFGHJKLMNPQRSTVWXYZ"
    return sum(1 for char in word if char in consonants)

def select_words(s, n):
    if not s:
        return []
    return [word for word in s.split() if count_consonants(word) == n]
