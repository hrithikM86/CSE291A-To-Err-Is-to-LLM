from typing import List


def parse_music(music_string: str) -> List[int]:
    note_values = {
        "o": 4,
        "o|": 2,
        ".|": 1,
    }

    return [note_values[token] for token in music_string.split()]
