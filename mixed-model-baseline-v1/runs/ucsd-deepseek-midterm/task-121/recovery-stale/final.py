def solution(lst):
    total = 0
    for i in range(0, len(lst), 2):
        value = lst[i]
        if value % 2 != 0:
            total += value
    return total
