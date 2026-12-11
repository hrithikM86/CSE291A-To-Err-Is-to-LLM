"""Code-fault injection for run_loop.py: small seeded mutations of the Coder's code.

The Coder's own output is never edited. A mutated copy is what gets delivered
to the next consumers (the test run and the Test Engineer), so lineage records
the change as a mismatch on those edges, exactly like the PM message
substitution. Mutations are source edits of one node each, so the rest of the
file is delivered byte for byte. Nothing here executes code.
"""
import ast
import difflib
import random

COMPARE_SWAPS = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt,
                 ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.In: ast.NotIn, ast.NotIn: ast.In,
                 ast.Is: ast.IsNot, ast.IsNot: ast.Is}
BINOP_SWAPS = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Add,
               ast.FloorDiv: ast.Mod, ast.Mod: ast.FloorDiv}
BOOLOP_SWAPS = {ast.And: ast.Or, ast.Or: ast.And}


def _offsets(source):
    starts, total = [], 0
    for line in source.splitlines(keepends=True):
        starts.append(total)
        total += len(line.encode('utf-8'))
    return starts


def _replace(source, node, text):
    """Replace exactly the source of `node` (AST columns are UTF-8 byte offsets)."""
    data = source.encode('utf-8')
    starts = _offsets(source)
    start = starts[node.lineno - 1] + node.col_offset
    end = starts[node.end_lineno - 1] + node.end_col_offset
    return (data[:start] + text.encode('utf-8') + data[end:]).decode('utf-8')


def _candidates(tree):
    """(description, node, replacement node) for every single-node mutation site."""
    docstrings = {id(n.body[0].value) for n in ast.walk(tree)
                  if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                  and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
    found = []
    for node in ast.walk(tree):
        if not hasattr(node, 'lineno'):
            continue
        line = node.lineno
        if isinstance(node, ast.Compare) and len(node.ops) == 1 and type(node.ops[0]) in COMPARE_SWAPS:
            new = type(node.ops[0])
            found.append((f'line {line}: comparison {new.__name__} -> {COMPARE_SWAPS[new].__name__}', node,
                          ast.Compare(left=node.left, ops=[COMPARE_SWAPS[new]()], comparators=node.comparators)))
        elif isinstance(node, ast.BinOp) and type(node.op) in BINOP_SWAPS:
            op = type(node.op)
            found.append((f'line {line}: operator {op.__name__} -> {BINOP_SWAPS[op].__name__}', node,
                          ast.BinOp(left=node.left, op=BINOP_SWAPS[op](), right=node.right)))
        elif isinstance(node, ast.BoolOp) and type(node.op) in BOOLOP_SWAPS:
            op = type(node.op)
            found.append((f'line {line}: boolean {op.__name__} -> {BOOLOP_SWAPS[op].__name__}', node,
                          ast.BoolOp(op=BOOLOP_SWAPS[op](), values=node.values)))
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            found.append((f'line {line}: removed "not"', node, node.operand))
        elif isinstance(node, ast.Constant) and id(node) not in docstrings:
            if isinstance(node.value, bool):
                found.append((f'line {line}: constant {node.value} -> {not node.value}', node,
                              ast.Constant(value=not node.value)))
            elif isinstance(node.value, int):
                found.append((f'line {line}: constant {node.value} -> {node.value + 1}', node,
                              ast.Constant(value=node.value + 1)))
    return found


def mutants(code, seed):
    """Every valid single-node mutant of `code`, in a seeded order: [(description, mutated code)]."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []
    out = []
    for description, node, replacement in _candidates(tree):
        text = ast.unparse(replacement)
        if isinstance(node, (ast.Compare, ast.BinOp, ast.BoolOp, ast.UnaryOp)):
            text = f'({text})'
        mutated = _replace(code, node, text)
        try:
            ast.parse(mutated)
        except SyntaxError:
            continue
        if mutated != code:
            out.append((description, mutated))
    random.Random(seed).shuffle(out)
    return out


def diff(before, after):
    return '\n'.join(difflib.unified_diff(before.splitlines(), after.splitlines(),
                                          fromfile='coder_output.py', tofile='delivered.py', lineterm=''))
