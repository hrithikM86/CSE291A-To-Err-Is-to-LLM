from typing import List

def all_prefixes(string: str) -> List[str]:
    prefixes = []
    if not string:
        return prefixes
    for i in range(len(string) + 1):
        prefixes.append(string[:i])
    return prefixes
