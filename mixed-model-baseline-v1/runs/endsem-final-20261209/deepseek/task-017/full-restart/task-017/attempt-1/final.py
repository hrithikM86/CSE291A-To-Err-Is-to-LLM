from typing import List


def parse_music(music_string: str) -> List[int]:
    beat_values = {
        "o": 4,
        "o|": 2,
        ".|": 1,
    }

    beats: List[int] = []
    for token in music_string.split():
        if token not in beat_values:
            raise ValueError(f"Unrecognized musical token: {token!r}")
        beats.append(beat_values[token])

    return beats
