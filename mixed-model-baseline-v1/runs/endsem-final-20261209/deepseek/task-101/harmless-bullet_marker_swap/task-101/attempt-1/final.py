def words_string(s):
    """
    You will be given a string of words separated by commas or spaces. Your task is
    to split the string into words and return an array of the words.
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
