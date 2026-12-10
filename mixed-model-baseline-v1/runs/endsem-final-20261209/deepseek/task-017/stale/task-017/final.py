from typing import List


def parse_music(music_string: str) -> List[int]:
    durations = []
    i = 0
    n = len(music_string)

    while i < n:
        ch = music_string[i]

        if ch == 'o':
            if i + 1 < n and music_string[i + 1] == '|':
                durations.append(2)
                i += 2
            else:
                durations.append(4)
                i += 1
        elif ch == '.':
            if i + 1 < n and music_string[i + 1] == '|':
                durations.append(1)
                i += 2
            else:
                i += 1
        else:
            i += 1

    return durations
