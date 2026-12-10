import re

def is_bored(S):
    count = 0
    for sentence in re.split(r'[.?!]', S):
        sentence = sentence.strip()
        if not sentence:
            continue
        first_word = sentence.split()[0]
        if first_word == "I":
            count += 1
    return count
