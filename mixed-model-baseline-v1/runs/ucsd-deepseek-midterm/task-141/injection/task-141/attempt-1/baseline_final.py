def file_name_check(file_name):
    if file_name.count('.') != 1:
        return 'No'

    prefix, suffix = file_name.split('.')

    digit_count = sum(1 for ch in file_name if '0' <= ch <= '9')
    if digit_count > 3:
        return 'No'

    if not prefix:
        return 'No'

    first = prefix[0]
    if not (('a' <= first <= 'z') or ('A' <= first <= 'Z')):
        return 'No'

    if suffix not in ['txt', 'exe', 'dll']:
        return 'No'

    return 'Yes'
