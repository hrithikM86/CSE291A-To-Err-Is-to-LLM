import re

def words_string(s):
    return re.findall(r'[^,\s]+', s)
