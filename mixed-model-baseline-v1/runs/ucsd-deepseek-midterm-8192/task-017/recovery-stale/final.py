from typing import List


def parse_music(music_string: str) -> List[int]:
    note_values = {
        "o": 4,
        "o|": 2,
        ".|": 1,
    }

    result = []
    for token in music_string.split():
        if token in note_values:
            result.append(note_values[token])

    return result
