def solution(lst):
    return sum(value for value in lst[::2] if value % 2 != 0)
