def fix_spaces(text):
    """
    Given a string text, replace all spaces in it with underscores,
    and if a string has more than 2 consecutive spaces,
    then replace all consecutive spaces with -

    fix_spaces("Example") == "Example"
    fix_spaces("Example 1") == "Example_1"
    fix_spaces(" Example 2") == "_Example_2"
    fix_spaces(" Example   3") == "_Example-3"
    """
    result = []
    i = 0
    n = len(text)

    while i < n:
        if text[i] != ' ':
            result.append(text[i])
            i += 1
        else:
            j = i
            while j < n and text[j] == ' ':
                j += 1

            run = j - i
            if run == 1:
                result.append('_')
            elif run == 2:
                result.append('__')
            else:
                result.append('-')

            i = j

    return ''.join(result)
