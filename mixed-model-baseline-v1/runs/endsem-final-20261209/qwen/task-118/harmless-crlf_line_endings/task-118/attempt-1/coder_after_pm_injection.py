def get_closest_vowel(word: str) -> str:
    vowels = "aeiouAEIOU"
    n = len(word)
    if n < 3:
        return ""
    
    closest_vowel = ""
    for i in range(n-2, 0, -1):
        if word[i] in vowels and not word[i+1] in vowels:
            closest_vowel = word[i]
            break
    
    return closest_vowel
