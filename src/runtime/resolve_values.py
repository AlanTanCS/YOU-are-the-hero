from collections.abc import Callable
from typing import cast

from exceptions import ExceptionContext, type_exception, variable_exception
from model.ast_nodes import ASTNode
from model.ast_nodes.collections import ListLiteral
from model.ast_nodes.primatives import Boolean, Identifier, Integer, String
from model.ast_nodes.values import (
    BinaryExpression,
    Expression,
    ExpressionValue,
    Function,
    Number,
    UnaryExpression,
    Value,
)
from model.context import StatementExecutionContext
from model.syntax import (
    AdditiveOperators,
    ComparisonOperators,
    MultiplicationOperators,
    UnaryOperators,
)


def handle_add(
    left: ASTNode, right: ASTNode, exception_context: ExceptionContext
) -> Integer | String:
    if isinstance(left, Integer) and isinstance(right, Integer):
        return Integer(int(left.value) + int(right.value))

    if isinstance(left, String) and isinstance(right, String):
        return String(left.value + right.value)

    raise type_exception.UnsupportedOperationException(
        exception_context, "+", type(left).__name__, type(right).__name__
    )


def handle_mult(
    left: ASTNode, right: ASTNode, exception_context: ExceptionContext
) -> Integer | String:
    if isinstance(left, Integer) and isinstance(right, Integer):
        return Integer(int(left.value) * int(right.value))

    if isinstance(left, Integer) and isinstance(right, String):
        return String(int(left.value) * right.value)

    if isinstance(left, String) and isinstance(right, Integer):
        return String(left.value * int(right.value))

    raise type_exception.UnsupportedOperationException(
        exception_context, "*", type(left).__name__, type(right).__name__
    )


def handle_div(
    left: ASTNode, right: ASTNode, exception_context: ExceptionContext
) -> Integer | String:
    if isinstance(left, Integer) and isinstance(right, Integer):
        return Integer(int(left.value) // int(right.value))

    raise type_exception.UnsupportedOperationException(
        exception_context, "/", type(left).__name__, type(right).__name__
    )


def handle_mod(
    left: ASTNode, right: ASTNode, exception_context: ExceptionContext
) -> Integer | String:
    if isinstance(left, Integer) and isinstance(right, Integer):
        return Integer(int(left.value) % int(right.value))

    raise type_exception.UnsupportedOperationException(
        exception_context, "%", type(left).__name__, type(right).__name__
    )


def handle_equals(
    left: ASTNode, right: ASTNode, exception_context: ExceptionContext
) -> bool:
    if isinstance(left, (String, Integer, Boolean)) and isinstance(
        right, (String, Integer, Boolean)
    ):
        return str(left.value) == str(right.value)
    return False


def handle_greater(
    left: ASTNode, right: ASTNode, exception_context: ExceptionContext
) -> bool:
    if isinstance(left, Integer) and isinstance(right, Integer):
        return int(left.value) > int(right.value)
    if isinstance(left, String) and isinstance(right, String):
        return left.value > right.value

    raise type_exception.UnsupportedOperationException(
        exception_context, ">", type(left).__name__, type(right).__name__
    )


def handle_less(
    left: ASTNode, right: ASTNode, exception_context: ExceptionContext
) -> bool:
    if isinstance(left, Integer) and isinstance(right, Integer):
        return int(left.value) < int(right.value)
    if isinstance(left, String) and isinstance(right, String):
        return left.value < right.value

    raise type_exception.UnsupportedOperationException(
        exception_context, "<", type(left).__name__, type(right).__name__
    )


def handle_negation(target: ASTNode, exception_context: ExceptionContext) -> Integer:
    if not isinstance(target, Integer):
        raise type_exception.UnsupportedOperationException(
            exception_context, "-", type(target).__name__
        )
    return Integer(-target.value)


operator_table: dict[
    AdditiveOperators | MultiplicationOperators | ComparisonOperators,
    Callable[[ASTNode, ASTNode, ExceptionContext], Integer | String | bool],
] = {
    AdditiveOperators.ADD: handle_add,
    MultiplicationOperators.MULT: handle_mult,
    MultiplicationOperators.DIV: handle_div,
    MultiplicationOperators.MOD: handle_mod,
    ComparisonOperators.EQUALS: handle_equals,
    ComparisonOperators.GREATER: handle_greater,
    ComparisonOperators.LESS: handle_less,
}

unary_operator_table: dict[
    UnaryOperators,
    Callable[[ASTNode, ExceptionContext], Integer],
] = {
    UnaryOperators.NEGATION: handle_negation,
}


def resolve_unary_operation(
    value: ASTNode,
    operator: UnaryOperators,
    symbol_table: dict,
    context: StatementExecutionContext,
) -> Integer | String | bool:
    if isinstance(value, ExpressionValue | Value | UnaryExpression):
        value = resolve_value(value.value, symbol_table, context)

    return unary_operator_table[operator](value, context.exception_context)


def resolve_binary_operation(
    left: ASTNode,
    right: ASTNode,
    operator: MultiplicationOperators | AdditiveOperators | ComparisonOperators,
    symbol_table: dict,
    context: StatementExecutionContext,
) -> Integer | String | bool:
    if left not in (String, Integer):
        left = resolve_value(left, symbol_table, context)
    if right not in (String, Integer):
        right = resolve_value(right, symbol_table, context)

    return operator_table[operator](left, right, context.exception_context)


def resolve_value(
    root: ASTNode,
    symbol_table: dict,
    context: StatementExecutionContext,
) -> Integer | String | ListLiteral | Boolean:
    if isinstance(root, Number):
        root = root.number
    if isinstance(root, Identifier):
        if root.value not in symbol_table:
            raise variable_exception.VariableNotSetException(
                context.exception_context, root.value
            )
        return symbol_table[root.value]
    elif isinstance(root, (Expression, ExpressionValue)):
        return resolve_value(root.value, symbol_table, context)
    elif isinstance(root, UnaryExpression):
        return cast(
            Integer | String,
            resolve_unary_operation(
                root.value,
                root.operator,
                symbol_table,
                context,
            ),
        )
    elif isinstance(root, BinaryExpression):
        return cast(
            Integer | String,
            resolve_binary_operation(
                root.left,
                root.right,
                root.operator,
                symbol_table,
                context,
            ),
        )
    else:
        if isinstance(root, Function):
            context.statement = root.function
            value = context.dispatch(context)
            value = cast(ASTNode, value)
            root = resolve_value(value, symbol_table, context)
        # Node is primative or list
        assert isinstance(root, Integer | String | ListLiteral | Boolean), (
            f"Internal error: Cannot resolve value {type(root)}"
        )

        return root
