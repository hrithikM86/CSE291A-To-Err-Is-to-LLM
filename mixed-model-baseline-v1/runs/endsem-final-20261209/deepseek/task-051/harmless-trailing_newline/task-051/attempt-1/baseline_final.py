def remove_vowels(text):
    vowels = set("aeiouAEIOU")
    result = []
    for ch in text:
        if ch not in vowels:
            result.append(ch)
    return "".join(result)
