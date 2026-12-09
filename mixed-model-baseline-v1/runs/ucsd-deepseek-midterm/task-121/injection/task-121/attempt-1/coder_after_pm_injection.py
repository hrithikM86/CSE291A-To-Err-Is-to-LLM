def solution(lst):
    total = 0
    for i, value in enumerate(lst):
        if i % 2 == 0 and value % 2 != 0:
            total += value
    return total
