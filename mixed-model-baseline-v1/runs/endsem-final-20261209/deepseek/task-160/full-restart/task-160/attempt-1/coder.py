def do_algebra(operator, operand):
    precedence = {
        '+': 1,
        '-': 1,
        '*': 2,
        '//': 2,
        '**': 3,
    }

    def apply(op, a, b):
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
        raise ValueError("Unsupported operator: " + str(op))

    values = [operand[0]]
    ops = []

    for i, op in enumerate(operator):
        while ops:
            top = ops[-1]
            if precedence[top] > precedence[op] or (
                precedence[top] == precedence[op] and op != '**'
            ):
                b = values.pop()
                a = values.pop()
                ops.pop()
                values.append(apply(top, a, b))
            else:
                break

        ops.append(op)
        values.append(operand[i + 1])

    while ops:
        b = values.pop()
        a = values.pop()
        op = ops.pop()
        values.append(apply(op, a, b))

    return values[0]
