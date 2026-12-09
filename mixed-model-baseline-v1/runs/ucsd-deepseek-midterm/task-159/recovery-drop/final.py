def eat(number, need, remaining):
    eaten_now = min(need, remaining)
    total_eaten = number + eaten_now
    carrots_left = remaining - eaten_now
    return [total_eaten, carrots_left]
