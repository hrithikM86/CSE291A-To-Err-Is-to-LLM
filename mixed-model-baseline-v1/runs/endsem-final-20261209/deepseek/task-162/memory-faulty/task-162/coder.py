import hashlib

def string_to_md5(text):
    """
    Given a string 'text', return its md5 hash equivalent string.
    If 'text' is an empty string, return None.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if text == "":
        return None
    return hashlib.md5(text.lower().encode("utf-8")).hexdigest()
