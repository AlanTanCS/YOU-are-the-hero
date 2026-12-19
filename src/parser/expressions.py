from typing import cast

from exceptions import syntax_exception
from model.ast_nodes.listnodes import ListGet, ListLength
from model.ast_nodes.values import (
    BinaryExpression,
    ComparisonExpression,
    Expression,
    ExpressionValue,
    Function,
    UnaryExpression,
)
from model.context import StatementParseContext
from model.syntax import (
    AdditiveOperators,
    ComparisonOperators,
    MultiplicationOperators,
    UnaryOperators,
)
from model.value_types import Types
from parser.primatives import parse_primative


def parse_expression(context: StatementParseContext) -> Expression:
    expression = parse_comparison_expr(context)
    return Expression(expression)


def parse_comparison_expr(
    context: StatementParseContext,
) -> UnaryExpression | BinaryExpression | ExpressionValue | ComparisonExpression:
    left = parse_additive_expr(context)
    # left = Comparison(parse_additive_expr(context), None, None)
    if context.position < len(context.line):
        operator = context.line[context.position]
        if operator.type in Types.COMPARISON_OPERATOR:
            context.position += 1
            right = parse_additive_expr(context)
            left = ComparisonExpression(
                left, ComparisonOperators(operator.value), right
            )

    return left


def parse_additive_expr(
    context: StatementParseContext,
) -> UnaryExpression | BinaryExpression | ExpressionValue | ComparisonExpression:
    left = parse_mult_expr(context)

    while context.position < len(context.line):
        operator = context.line[context.position]

        if operator.type in Types.ADDITIVE_OPERATOR:
            context.position += 1
            right = parse_mult_expr(context)
            left = BinaryExpression(left, AdditiveOperators(operator.value), right)
        elif (
            operator.type == Types.UNARY_OPERATOR
            and operator.value == UnaryOperators.NEGATION
        ):
            # Special handling to allow negation to be used as an operator
            context.position += 1
            right = parse_mult_expr(context)
            negated_right = UnaryExpression(right, UnaryOperators.NEGATION)
            left = BinaryExpression(left, AdditiveOperators.ADD, negated_right)
        else:
            break

    return left


def parse_mult_expr(
    context: StatementParseContext,
) -> UnaryExpression | BinaryExpression | ExpressionValue | ComparisonExpression:
    left = parse_unary_expr(context)

    while (
        context.position < len(context.line)
        and context.line[context.position].type in Types.MULTIPLICATION_OPERATOR
    ):
        operator = context.line[context.position]
        context.position += 1

        right = parse_unary_expr(context)
        left = BinaryExpression(left, MultiplicationOperators(operator.value), right)

    return left


def parse_unary_expr(
    context: StatementParseContext,
) -> UnaryExpression | ExpressionValue | BinaryExpression | ComparisonExpression:
    token = context.line[context.position]

    if token.type == Types.UNARY_OPERATOR:
        context.position += 1
        target = parse_unary_expr(context)
        return UnaryExpression(target, UnaryOperators.NEGATION)

    return parse_expr_value(context)


def parse_expr_value(
    context: StatementParseContext,
) -> UnaryExpression | BinaryExpression | ExpressionValue | ComparisonExpression:
    current_token = context.line[context.position]

    if current_token.type in (
        Types.STRING,
        Types.INTEGER,
        Types.VARIABLE,
        Types.BOOLEAN,
    ):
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
        expression = parse_comparison_expr(context)

        if (
            context.position >= len(context.line)
            or context.line[context.position].type != Types.EXPRESSION_END
        ):
            if context.line[context.position].type == Types.COMPARISON_OPERATOR:
                raise syntax_exception.ChainedConditionException(
                    context.exception_context
                )
            print(context.line[context.position].type)
            raise SyntaxError("Expected closing parenthesis")

        context.position += 1
        return expression

    raise syntax_exception.InvalidExpressionException(context.exception_context)
