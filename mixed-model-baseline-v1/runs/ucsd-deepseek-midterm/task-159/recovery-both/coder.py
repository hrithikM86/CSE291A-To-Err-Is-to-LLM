def eat(number, need, remaining):
    eaten_now = min(need, remaining)
    return [number + eaten_now, remaining - eaten_now]
