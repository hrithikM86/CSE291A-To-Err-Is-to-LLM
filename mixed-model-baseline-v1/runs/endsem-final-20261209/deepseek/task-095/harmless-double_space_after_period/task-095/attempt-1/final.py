def check_dict_case(dict):
    """
    Given a dictionary, return True if all keys are strings in lower
    case or all keys are strings in upper case, else return False.
    The function should return False if the given dictionary is empty.
    """
    if not dict:
        return False

    keys = list(dict.keys())

    if not all(isinstance(key, str) for key in keys):
        return False

    return all(key.islower() for key in keys) or all(key.isupper() for key in keys)
