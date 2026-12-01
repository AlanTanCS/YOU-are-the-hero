from collections.abc import Callable

from exceptions import argument_exception, type_exception
from model.ast_nodes.collections import ListLiteral
from model.ast_nodes.listnodes import (
    ListGet,
    ListIndex,
    ListInsert,
    ListLength,
    ListRemove,
    ListSet,
    ListStatement,
)
from model.ast_nodes.primatives import Identifier, String
from model.ast_nodes.values import Value
from model.context import StatementParseContext
from model.syntax import ListKeywords
from model.value_types import Types
from parser.collections import parse_list_literal
from parser.expressions import parse_expression
from parser.parser_helper import parse_value
from parser.primatives import parse_primative


def parse_target(context: StatementParseContext) -> Identifier | ListLiteral:

    if context.line[context.position].type == Types.VARIABLE:
        target = parse_primative(context.line[context.position])
        assert isinstance(target, Identifier)
    elif context.line[context.position].type == Types.LIST_START:
        context.position += 1
        target = parse_list_literal(context)
    else:
        raise type_exception.UnexpectedTypeException(
            context.exception_context,
            [Identifier.__name__, ListLiteral.__name__],
        )

    context.position += 1
    return target


def parse_list_index(context: StatementParseContext) -> ListIndex:

    if context.line[context.position].type in (Types.INTEGER, Types.VARIABLE):
        source = parse_primative(context.line[context.position])
        assert not isinstance(source, String)
        context.position += 1
    elif context.line[context.position].type == Types.EXPRESSION_START:
        source = parse_expression(context)

    return ListIndex(source)


def parse_target_index(
    context: StatementParseContext,
) -> tuple[Identifier | ListLiteral, ListIndex]:
    target = parse_target(context)

    index = parse_list_index(context)

    if context.position != len(context.line):
        raise argument_exception.InvalidNumberOfArgumentsException(
            context.exception_context, 2, len(context.line) - 1
        )

    return target, index


def parse_target_index_source(
    context: StatementParseContext,
) -> tuple[Identifier | ListLiteral, ListIndex, Value]:
    target = parse_target(context)

    index = parse_list_index(context)

    source = parse_value(context)

    if context.position != len(context.line):
        raise argument_exception.InvalidNumberOfArgumentsException(
            context.exception_context, 3, len(context.line) - 1
        )

    return target, index, source


def parse_get(context: StatementParseContext) -> ListGet:
    target, index = parse_target_index(context)

    return ListGet(target, index)


def parse_set(context: StatementParseContext) -> ListSet:
    target, index, source = parse_target_index_source(context)

    return ListSet(target, index, source)


def parse_insert(context: StatementParseContext) -> ListInsert:
    target, index, source = parse_target_index_source(context)

    return ListInsert(target, index, source)


def parse_remove(context: StatementParseContext) -> ListRemove:
    target, index = parse_target_index(context)

    return ListRemove(target, index)


def parse_length(context: StatementParseContext) -> ListLength:
    target = parse_target(context)

    if context.position != len(context.line):
        raise argument_exception.InvalidNumberOfArgumentsException(
            context.exception_context, 1, len(context.line) - 1
        )

    return ListLength(target)


keyword_table: dict[
    ListKeywords,
    Callable[
        [StatementParseContext],
        ListGet | ListSet | ListInsert | ListRemove | ListLength,
    ],
] = {
    ListKeywords.GET: parse_get,
    ListKeywords.SET: parse_set,
    ListKeywords.INSERT: parse_insert,
    ListKeywords.REMOVE: parse_remove,
    ListKeywords.LENGTH: parse_length,
}


def parse_list_statement(
    context: StatementParseContext,
) -> ListStatement:
    # Consume the keyword
    enum_value = context.line[0].value
    context.position += 1
    return ListStatement(keyword_table[enum_value](context))
