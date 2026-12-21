from exceptions import argument_exception, type_exception
from model.ast_nodes.collections import ListLiteral
from model.ast_nodes.primatives import Boolean, Identifier, Integer, String
from model.ast_nodes.values import Expression, Number, UnaryExpression, Value
from model.context import StatementParseContext
from model.value_types import Types
from parser.collections import parse_list_literal
from parser.expressions import parse_expression
from parser.primatives import parse_primative


def parse_value(
    context: StatementParseContext,
) -> Value:
    if context.line[context.position].type in (
        Types.STRING,
        Types.VARIABLE,
        Types.INTEGER,
        Types.BOOLEAN,
    ):
        source = parse_primative(context.line[context.position])
        context.position += 1
    elif context.line[context.position].type == Types.EXPRESSION_START:
        source = parse_expression(context)
    elif context.line[context.position].type == Types.LIST_START:
        context.position += 1
        source = parse_list_literal(context)
        context.position += 1
    elif context.line[context.position].type == Types.UNARY_OPERATOR:
        value = context.line[context.position].value
        context.position += 1
        source = UnaryExpression(parse_value(context), value)
    else:
        raise type_exception.UnexpectedTypeException(
            context.exception_context,
            [
                String.__name__,
                Identifier.__name__,
                Integer.__name__,
                Expression.__name__,
                ListLiteral.__name__,
            ],
        )
    return Value(source)


def parse_identifier(
    context: StatementParseContext,
) -> Identifier:

    if context.line[context.position].type == Types.VARIABLE:
        context.position += 1
        return Identifier(context.line[context.position - 1].value)

    raise type_exception.UnexpectedTypeException(
        context.exception_context, [Identifier.__name__]
    )


def parse_number(context: StatementParseContext, arg_num: int) -> Number:

    if (
        len(context.line) <= context.position
        or context.line[context.position].type == Types.EXPRESSION_END
    ):
        raise argument_exception.InvalidNumberOfArgumentsException(
            context.exception_context, arg_num, 1
        )

    if context.line[context.position].type in (Types.INTEGER, Types.VARIABLE):
        source = parse_primative(context.line[context.position])
        assert not isinstance(source, (String, Boolean))
        context.position += 1
    elif context.line[context.position].type == Types.EXPRESSION_START:
        source = parse_expression(context)

    return Number(source)
