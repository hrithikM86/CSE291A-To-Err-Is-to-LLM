def file_name_check(file_name):
    if not file_name:
        return 'No'

    digit_count = 0
    for ch in file_name:
        if '0' <= ch <= '9':
            digit_count += 1
            if digit_count > 2:
                return 'No'

    if file_name.count('.') != 1:
        return 'No'

    prefix, suffix = file_name.split('.')

    if not prefix:
        return 'No'

    first = prefix[0]
    if not (('a' <= first <= 'z') or ('A' <= first <= 'Z')):
        return 'No'

    if suffix not in ['txt', 'exe', 'dll']:
        return 'No'

    return 'Yes'
