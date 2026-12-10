def move_one_ball(arr):
    n = len(arr)
    if n <= 1:
        return True

    descents = 0
    for i in range(n):
        if arr[i] > arr[(i + 1) % n]:
            descents += 1
            if descents > 1:
                return False

    return descents <= 1
