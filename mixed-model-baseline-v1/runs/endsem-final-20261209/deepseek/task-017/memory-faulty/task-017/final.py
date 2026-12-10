from typing import List


def parse_music(music_string: str) -> List[int]:
    durations = []
    note_values = {
        'o': 4,
        'o|': 2,
        '.|': 1,
    }

    for token in music_string.split():
        if token in note_values:
            durations.append(note_values[token])

    return durations
