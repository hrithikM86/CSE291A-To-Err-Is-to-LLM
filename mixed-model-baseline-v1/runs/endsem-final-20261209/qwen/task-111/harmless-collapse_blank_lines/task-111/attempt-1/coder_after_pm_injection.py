def histogram(test: str) -> dict:
    if not test:
        return {}
    
    letter_list = test.split()
    frequency_count = {}
    
    for letter in letter_list:
        if letter in frequency_count:
            frequency_count[letter] += 1
        else:
            frequency_count[letter] = 1
    
    max_frequency = max(frequency_count.values(), default=0)
    result = {letter: count for letter, count in frequency_count.items() if count == max_frequency}
    
    return result
