from typing import cast

from exceptions import syntax_exception
from model.ast_nodes.listnodes import ListGet, ListLength, ListStatement
from model.ast_nodes.values import (
    BinaryExpression,
    Expression,
    ExpressionValue,
    Function,
)
from model.context import StatementParseContext
from model.syntax import ArithmeticOperators, MultiplicationOperators
from model.value_types import Types
from parser.primatives import parse_primative


def parse_expression(context: StatementParseContext) -> Expression:

    expression = parse_additive_expr(context)
    return Expression(expression)


def parse_additive_expr(
    context: StatementParseContext,
) -> BinaryExpression | ExpressionValue:
    left = parse_mult_expr(context)

    while (
        context.position < len(context.line)
        and context.line[context.position].type in Types.ARITHMETIC_OPERATOR
    ):
        operator = context.line[context.position]
        context.position += 1

        right = parse_mult_expr(context)
        left = BinaryExpression(left, ArithmeticOperators(operator.value), right)

    return left


def parse_mult_expr(
    context: StatementParseContext,
) -> BinaryExpression | ExpressionValue:
    left = parse_expr_value(context)

    while (
        context.position < len(context.line)
        and context.line[context.position].type in Types.MULTIPLICATION_OPERATOR
    ):
        operator = context.line[context.position]
        context.position += 1

        right = parse_expr_value(context)
        left = BinaryExpression(left, MultiplicationOperators(operator.value), right)

    return left


def parse_expr_value(
    context: StatementParseContext,
) -> BinaryExpression | ExpressionValue:
    current_token = context.line[context.position]

    if current_token.type in (Types.STRING, Types.INTEGER, Types.VARIABLE):
        context.position += 1
        return ExpressionValue(parse_primative(current_token))
    elif current_token.type == Types.KEYWORD:
        assert current_token.namespace, (
            "Internal error: Cannot have a keyword without a namespace"
        )
        value = context.dispatch[current_token.namespace](context)
        value = cast(ListGet | ListLength, value)
        return ExpressionValue(Function(value))

    if current_token.type == Types.EXPRESSION_START:
        context.position += 1
        expression = parse_additive_expr(context)

        if (
            context.position >= len(context.line)
            or context.line[context.position].type != Types.EXPRESSION_END
        ):
            raise SyntaxError("Expected closing parenthesis")

        context.position += 1
        return expression

    raise syntax_exception.InvalidExpressionException(context.exception_context)
