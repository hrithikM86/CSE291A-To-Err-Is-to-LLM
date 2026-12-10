from typing import List

def parse_music(music_string: str) -> List[int]:
    durations = []
    if not music_string:
        return durations
    
    for char in music_string:
        if char == 'o':
            durations.append(4)
        elif char == 'o|':
            durations.append(2)
        elif char == '.|':
            durations.append(1)
    
    return durations
