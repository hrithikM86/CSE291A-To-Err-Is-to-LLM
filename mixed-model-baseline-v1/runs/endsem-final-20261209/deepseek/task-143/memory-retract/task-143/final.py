def words_in_sentence(sentence):
    def is_prime(n):
        if n < 2:
            return False
        d = 2
        while d * d <= n:
            if n % d == 0:
                return False
            d += 1
        return True

    result = []
    for word in sentence.split():
        if is_prime(len(word)):
            result.append(word)
    return " ".join(result)
