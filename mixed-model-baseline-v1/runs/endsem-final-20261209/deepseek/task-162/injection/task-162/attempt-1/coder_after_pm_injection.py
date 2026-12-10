import hashlib

def string_to_md5(text):
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if text == "":
        return None
    return hashlib.md5(text.encode("utf-8")).hexdigest()
