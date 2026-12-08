def triples_sum_to_zero(l: list):
    n = len(l)
    if n < 3:
        return False

    arr = sorted(l)

    for i in range(n - 2):
        if i > 0 and arr[i] == arr[i - 1]:
            continue

        left = i + 1
        right = n - 1

        while left < right:
            total = arr[i] + arr[left] + arr[right]

            if total == 0:
                return True
            elif total < 0:
                left += 1
            else:
                right -= 1

    return False
