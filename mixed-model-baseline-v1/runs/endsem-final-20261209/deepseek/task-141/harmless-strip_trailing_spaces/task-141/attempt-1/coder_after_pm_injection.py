def file_name_check(file_name):
    if sum('0' <= ch <= '9' for ch in file_name) > 3:
        return 'No'

    if file_name.count('.') != 1:
        return 'No'

    prefix, suffix = file_name.split('.')

    if not prefix:
        return 'No'

    if not (('a' <= prefix[0] <= 'z') or ('A' <= prefix[0] <= 'Z')):
        return 'No'

    if suffix not in ['txt', 'exe', 'dll']:
        return 'No'

    return 'Yes'
