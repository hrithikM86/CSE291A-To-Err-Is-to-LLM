def words_string(s):
    """
    You will be given a string of words separated by commas or spaces. Your task is
    to split the string into words and return an array of the words.
    
    For example:
    words_string("Hi, my name is John") == ["Hi", "my", "name", "is", "John"]
    words_string("One, two, three, four, five, six") == ["One", "two", "three", "four", "five", "six"]
    """
    result = []
    current = ""
    for ch in s:
        if ch == "," or ch == " ":
            if current:
                result.append(current)
                current = ""
        else:
            current += ch
    if current:
        result.append(current)
    return result
