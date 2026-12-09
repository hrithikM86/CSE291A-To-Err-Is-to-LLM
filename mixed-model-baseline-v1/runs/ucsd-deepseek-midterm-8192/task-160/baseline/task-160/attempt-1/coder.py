def do_algebra(operator, operand):
    precedence = {
        '+': 1,
        '-': 1,
        '*': 2,
        '//': 2,
        '**': 3,
    }

    def apply(a, op, b):
        if op == '+':
            return a + b
        if op == '-':
            return a - b
        if op == '*':
            return a * b
        if op == '//':
            return a // b
        if op == '**':
            return a ** b
        raise ValueError("Unsupported operator: " + op)

    values = [operand[0]]
    ops = []

    for i, curr in enumerate(operator):
        while ops:
            top = ops[-1]
            if precedence[top] > precedence[curr] or (
                precedence[top] == precedence[curr] and curr != '**'
            ):
                op = ops.pop()
                b = values.pop()
                a = values.pop()
                values.append(apply(a, op, b))
            else:
                break

        ops.append(curr)
        values.append(operand[i + 1])

    while ops:
        op = ops.pop()
        b = values.pop()
        a = values.pop()
        values.append(apply(a, op, b))

    return values[-1]
