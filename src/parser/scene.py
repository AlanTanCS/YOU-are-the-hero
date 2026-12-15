from collections.abc import Callable
from tkinter import Variable
from typing import NoReturn, cast

from exceptions import argument_exception, syntax_exception, type_exception
from model.ast_nodes.entry import EntryAction
from model.ast_nodes.listnodes import ListStatement
from model.ast_nodes.primatives import Boolean, Identifier, Integer, Name, String
from model.ast_nodes.scene import (
    CastStatement,
    ConditionalStatement,
    GotoStatement,
    GotoType,
    InputStatement,
    NodeDeclaration,
    PrintStatement,
    SceneAction,
    SetStatement,
)
from model.ast_nodes.values import Comparison, Expression
from model.context import StatementParseContext
from model.syntax import ComparisonOperators, SceneKeywords, TypeCasts
from model.value_types import Types
from parser.expressions import parse_expression
from parser.parser_helper import parse_identifier, parse_value
from parser.primatives import parse_primative


def parse_node(context: StatementParseContext) -> NodeDeclaration:
    if context.line[context.position].type in (
        Types.STRING,
        Types.VARIABLE,
        Types.INTEGER,
    ):
        location = parse_primative(context.line[1])
        if isinstance(location, Identifier):
            return NodeDeclaration(Name(location))

    raise type_exception.UnexpectedTypeException(
        context.exception_context, [Identifier.__name__]
    )


def parse_print(context: StatementParseContext) -> PrintStatement:
    target = parse_value(context)

    if context.position != len(context.line):
        raise argument_exception.InvalidNumberOfArgumentsException(
            context.exception_context, 1, len(context.line) - 1
        )

    return PrintStatement(target)


def parse_if_then(context: StatementParseContext) -> ConditionalStatement:
    operands = []
    operators = []
    then_found = False
    while context.position < len(context.line):
        if context.line[context.position].value == SceneKeywords.THEN:
            then_found = True
            context.position += 1
            break
        else:
            if context.line[context.position].type in Types.COMPARISON_OPERATOR:
                operators.append(
                    ComparisonOperators(context.line[context.position].value)
                )
            elif context.line[context.position].type == Types.EXPRESSION_START:
                expr = parse_expression(context)
                operands.append(expr)
                continue
            elif context.line[context.position].type in (
                Types.INTEGER,
                Types.STRING,
                Types.VARIABLE,
                Types.BOOLEAN,
            ):
                operands.append(parse_primative(context.line[context.position]))
            else:
                raise type_exception.UnexpectedTypeException(
                    context.exception_context,
                    [
                        Integer.__name__,
                        String.__name__,
                        Variable.__name__,
                        Expression.__name__,
                    ],
                )
        context.position += 1

    if len(operands) != len(operators) + 1:
        raise syntax_exception.InvalidConditionException(context.exception_context)

    if len(operands) == 1 and not isinstance(operands[0], Boolean):
        raise syntax_exception.InvalidConditionException(context.exception_context)

    if not then_found:
        raise syntax_exception.MissingKeywordException(
            context.exception_context, SceneKeywords.THEN
        )

    if context.line[context.position].type not in Types.KEYWORD:
        raise syntax_exception.UnknownKeywordException(
            context.exception_context, context.line[context.position].value
        )

    # Consume "Then"
    namespace = context.line[context.position].namespace
    assert namespace, "Internal error: Cannot have a keyword without a namespace"
    action = context.dispatch[namespace](context)

    return ConditionalStatement(
        Comparison(operands, operators), cast(SceneAction, action)
    )


def parse_goto(context: StatementParseContext) -> GotoStatement:
    if context.line[context.position].value not in GotoType:
        raise syntax_exception.UnknownKeywordException(
            context.exception_context, context.line[context.position].value
        )
    type = GotoType(context.line[context.position].value)
    context.position += 1

    identifier = parse_identifier(context)

    if len(context.line) != context.position:
        raise argument_exception.InvalidNumberOfArgumentsException(
            context.exception_context, 2, len(context.line) - 1
        )

    return GotoStatement(type, identifier)


def parse_input(context: StatementParseContext) -> InputStatement:
    identifier = parse_identifier(context)

    if len(context.line) != context.position:
        raise argument_exception.InvalidNumberOfArgumentsException(
            context.exception_context, 1, len(context.line) - 1
        )

    return InputStatement(identifier)


def parse_set(context: StatementParseContext) -> SetStatement:
    identifier = parse_identifier(context)
    value = parse_value(context)

    if len(context.line) != context.position:
        raise argument_exception.InvalidNumberOfArgumentsException(
            context.exception_context, 2, len(context.line) - 1
        )

    return SetStatement(identifier, value)


def parse_cast(context: StatementParseContext) -> CastStatement:
    target = parse_value(context)

    if context.line[context.position].type not in Types.TYPE:
        raise type_exception.UnexpectedTypeException(
            context.exception_context,
            ["Type"],
        )
    type = TypeCasts(context.line[context.position].value)
    context.position += 1

    return CastStatement(target, type)


def parse_then(context: StatementParseContext) -> NoReturn:
    raise syntax_exception.InvalidKeywordException(
        context.exception_context, SceneKeywords.THEN
    )


keyword_table: dict[
    SceneKeywords,
    Callable[
        [StatementParseContext],
        PrintStatement
        | InputStatement
        | SetStatement
        | ConditionalStatement
        | GotoStatement
        | EntryAction
        | ListStatement
        | NodeDeclaration
        | CastStatement,
    ],
] = {
    SceneKeywords.NODE: parse_node,
    SceneKeywords.PRINT: parse_print,
    SceneKeywords.IF: parse_if_then,
    SceneKeywords.GOTO: parse_goto,
    SceneKeywords.INPUT: parse_input,
    SceneKeywords.SET: parse_set,
    SceneKeywords.THEN: parse_then,
    SceneKeywords.CAST: parse_cast,
}


def parse_scene_statement(
    context: StatementParseContext,
) -> SceneAction | NodeDeclaration:
    # Consume the keyword
    enum_value = context.line[context.position].value
    context.position += 1
    return_value = keyword_table[enum_value](context)
    if isinstance(return_value, NodeDeclaration):
        return return_value
    return SceneAction(return_value)
