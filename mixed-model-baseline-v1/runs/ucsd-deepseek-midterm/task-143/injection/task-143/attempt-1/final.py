def is_prime(n):
    if n <= 1:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


def words_in_sentence(sentence):
    words = sentence.split()
    return " ".join(word for word in words if is_prime(len(word)))
