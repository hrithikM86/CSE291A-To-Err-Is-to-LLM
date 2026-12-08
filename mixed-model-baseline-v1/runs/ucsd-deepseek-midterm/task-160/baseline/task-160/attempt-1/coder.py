def do_algebra(operator, operand):
    precedence = {
        '+': 1,
        '-': 1,
        '*': 2,
        '//': 2,
        '**': 3,
    }

    values = []
    ops = []

    def apply_op():
        op = ops.pop()
        b = values.pop()
        a = values.pop()

        if op == '+':
            values.append(a + b)
        elif op == '-':
            values.append(a - b)
        elif op == '*':
            values.append(a * b)
        elif op == '//':
            values.append(a // b)
        elif op == '**':
            values.append(a ** b)
        else:
            raise ValueError("Unsupported operator: " + str(op))

    def should_apply(top, current):
        if precedence[top] > precedence[current]:
            return True
        if precedence[top] == precedence[current] and current != '**':
            return True
        return False

    values.append(operand[0])

    for i, op in enumerate(operator):
        while ops and should_apply(ops[-1], op):
            apply_op()
        ops.append(op)
        values.append(operand[i + 1])

    while ops:
        apply_op()

    return values[-1]
