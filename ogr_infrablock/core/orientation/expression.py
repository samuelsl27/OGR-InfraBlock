# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The expressions of the data of the user (spec 013, RF-17; decision 15): a safe evaluator.

An expression is read with Python's parser (``ast``) and only these are accepted: numbers; the names of the data of
RF-1 and ``trend``, ``plunge``; the operators + − * / and the power (``^`` or ``**``), the signs and the parentheses;
and the functions ``abs``, ``sqrt``, ``exp``, ``ln``, ``log10``, ``sin``, ``cos``, ``tan``, ``asin``, ``acos``,
``atan`` (in degrees, as every angle of the program), ``min``, ``max`` and ``pow``. Anything else is refused, saying
what and at which character; no code is ever run. The value is computed with numpy over arrays (every orientation and
combination at once).
"""

from __future__ import annotations

import ast
from dataclasses import dataclass
from typing import Callable, Mapping

import numpy as np

from ogr_infrablock.core.messages import FieldError


def _degrees(function: Callable) -> Callable:
    return lambda x: function(np.radians(x))


def _inverse(function: Callable) -> Callable:
    return lambda x: np.degrees(function(x))


#: decision 15: the functions, by name: (the function, how many arguments)
FUNCTIONS: dict[str, tuple[Callable, int]] = {
    "abs": (np.abs, 1), "sqrt": (np.sqrt, 1), "exp": (np.exp, 1), "ln": (np.log, 1), "log10": (np.log10, 1),
    "sin": (_degrees(np.sin), 1), "cos": (_degrees(np.cos), 1), "tan": (_degrees(np.tan), 1),
    "asin": (_inverse(np.arcsin), 1), "acos": (_inverse(np.arccos), 1), "atan": (_inverse(np.arctan), 1),
    "min": (np.minimum, 2), "max": (np.maximum, 2), "pow": (np.power, 2),
}
#: the operators, as the dialog lists them
OPERATORS = ("+", "-", "*", "/", "^", "(", ")")
_BINARY = {ast.Add: np.add, ast.Sub: np.subtract, ast.Mult: np.multiply, ast.Div: np.divide, ast.Pow: np.power}
_UNARY = {ast.USub: np.negative, ast.UAdd: np.positive}
#: what a node that is not allowed is called in the message
_WHAT = {ast.Attribute: "attribute", ast.Subscript: "index", ast.Compare: "comparison", ast.BoolOp: "and/or",
         ast.Lambda: "lambda", ast.IfExp: "if", ast.Starred: "*", ast.keyword: "keyword argument"}


def variable_names() -> tuple[str, ...]:
    """The names an expression may use: the data of RF-1, then the trend and the plunge."""

    from ogr_infrablock.core.orientation.data import DATA_KEYS

    return DATA_KEYS + ("trend", "plunge")


@dataclass(frozen=True)
class Compiled:
    """An expression checked: its tree and the names it reads."""

    text: str
    tree: ast.Expression
    names: tuple[str, ...]


def _column(text: str, node) -> int:
    """The character (from 1) of ``node`` in the text the user wrote (each ``^`` was written as ``**`` for the
    parser)."""

    offset = getattr(node, "col_offset", 0)
    written, parsed = 0, 0
    while parsed < offset and written < len(text):
        parsed += 2 if text[written] == "^" else 1
        written += 1
    return written + 1


def compile_expression(text: str, path: str = "expression") -> Compiled:
    """The expression checked (decision 15); a :class:`FieldError` by ``path`` says what is refused and where."""

    if not text.strip():
        raise FieldError("expression.empty", path)
    original = text
    text = original.strip()  # the parser refuses a leading space; the characters are counted on what was written
    lead = len(original) - len(original.lstrip())
    try:
        tree = ast.parse(text.replace("^", "**"), mode="eval")
    except SyntaxError as error:
        if not error.offset:  # the parser says nothing: what is missing is at the end (an operator left open)
            position = len(original.rstrip()) + 1
        else:
            position = _column(text, type("At", (), {"col_offset": error.offset - 1})) + lead
        raise FieldError("expression.syntax", path, position=str(position), detail=error.msg) from None
    names: list[str] = []
    allowed = variable_names()

    def visit(node) -> None:
        if isinstance(node, ast.Expression):
            visit(node.body)
        elif isinstance(node, ast.Constant):
            if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
                raise FieldError("expression.not_allowed", path, what=repr(node.value), position=str(_column(text, node) + lead))
        elif isinstance(node, ast.Name):
            if node.id not in allowed:
                raise FieldError("expression.name", path, name=node.id, position=str(_column(text, node) + lead))
            if node.id not in names:
                names.append(node.id)
        elif isinstance(node, ast.BinOp):
            if type(node.op) not in _BINARY:
                raise FieldError("expression.not_allowed", path, what=type(node.op).__name__,
                                 position=str(_column(text, node) + lead))
            visit(node.left)
            visit(node.right)
        elif isinstance(node, ast.UnaryOp):
            if type(node.op) not in _UNARY:
                raise FieldError("expression.not_allowed", path, what=type(node.op).__name__,
                                 position=str(_column(text, node) + lead))
            visit(node.operand)
        elif isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id not in FUNCTIONS:
                name = node.func.id if isinstance(node.func, ast.Name) else ast.unparse(node.func)
                raise FieldError("expression.function", path, name=name, position=str(_column(text, node) + lead))
            if node.keywords or any(isinstance(a, ast.Starred) for a in node.args):
                raise FieldError("expression.not_allowed", path, what="keyword argument",
                                 position=str(_column(text, node) + lead))
            count = FUNCTIONS[node.func.id][1]
            if len(node.args) != count:
                raise FieldError("expression.arguments", path, name=node.func.id, count=str(count))
            for argument in node.args:
                visit(argument)
        else:
            what = _WHAT.get(type(node), type(node).__name__)
            raise FieldError("expression.not_allowed", path, what=what, position=str(_column(text, node) + lead))

    visit(tree)
    return Compiled(original, tree, tuple(names))


def check(text: str, path: str = "expression") -> None:
    """Refuse an expression the evaluator would not accept (decision 15)."""

    compile_expression(text, path)


def evaluate(compiled: Compiled, variables: Mapping[str, np.ndarray],
             shape: tuple[int, ...] = ()) -> tuple[np.ndarray, int]:
    """The value of the expression over arrays of the same shape (or broadcastable), and how many points gave no real
    value from real data (a division by zero, the root of a negative number: they become NaN; a point whose data have
    no value stays without one and is not counted). ``shape``: that of the points, when the expression reads no datum."""

    def value(node):
        if isinstance(node, ast.Expression):
            return value(node.body)
        if isinstance(node, ast.Constant):
            return np.float64(node.value)
        if isinstance(node, ast.Name):
            return np.asarray(variables[node.id], dtype=float)
        if isinstance(node, ast.BinOp):
            return _BINARY[type(node.op)](value(node.left), value(node.right))
        if isinstance(node, ast.UnaryOp):
            return _UNARY[type(node.op)](value(node.operand))
        function = FUNCTIONS[node.func.id][0]
        return function(*(value(a) for a in node.args))

    with np.errstate(all="ignore"):
        result = np.asarray(value(compiled.tree), dtype=float)
    shape = np.broadcast_shapes(shape, result.shape, *(np.shape(variables[n]) for n in compiled.names))
    result = np.broadcast_to(result, shape).copy()
    inputs_finite = np.ones(shape, dtype=bool)
    for name in compiled.names:
        inputs_finite &= np.isfinite(np.broadcast_to(np.asarray(variables[name], dtype=float), shape))
    bad = ~np.isfinite(result) & inputs_finite
    result[bad] = np.nan
    return result, int(bad.sum())
