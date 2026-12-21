from collections.abc import Callable
from typing import NoReturn, cast

from exceptions import argument_exception, syntax_exception, type_exception
from model.ast_nodes.entry import EntryAction
from model.ast_nodes.listnodes import ListStatement
from model.ast_nodes.primatives import Boolean, Identifier, Name
from model.ast_nodes.scene import (
    CastStatement,
    ConditionalStatement,
    EndStatement,
    ForStatement,
    GotoStatement,
    GotoType,
    InputStatement,
    NodeDeclaration,
    PrintStatement,
    SceneAction,
    SetStatement,
    WhileStatement,
)
from model.ast_nodes.values import ComparisonExpression, Expression, ExpressionValue
from model.context import StatementParseContext
from model.syntax import SceneKeywords, TypeCasts
from model.value_types import Types
from parser.parser_helper import parse_identifier, parse_number, parse_value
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
    condition = parse_value(context)

    if context.line[context.position].value != SceneKeywords.THEN:
        arguments = 1
        while (
            context.position < len(context.line)
            and context.line[context.position].value != SceneKeywords.THEN
        ):
            arguments += 1
            context.position += 1
        if context.line[context.position].value != SceneKeywords.THEN:
            raise syntax_exception.MissingKeywordException(
                context.exception_context, SceneKeywords.THEN
            )
        raise argument_exception.InvalidNumberOfArgumentsException(
            context.exception_context, 1, arguments
        )

    context.position += 1

    value = condition.value

    if isinstance(value, Expression):
        inner_value = value.value

        if not isinstance(inner_value, (ComparisonExpression, ExpressionValue)):
            raise syntax_exception.InvalidConditionException(context.exception_context)

        if isinstance(inner_value, ExpressionValue) and not isinstance(
            inner_value.value, Boolean
        ):
            raise syntax_exception.InvalidConditionException(context.exception_context)

    elif not isinstance(value, Boolean):
        raise syntax_exception.InvalidConditionException(context.exception_context)

    # TODO hacky way to check for brackets

    if (
        context.line.pop(context.position).type != Types.EXPRESSION_START
        or context.line.pop().type != Types.EXPRESSION_END
    ):
        raise type_exception.UnexpectedTypeException(
            context.exception_context, [Expression.__name__]
        )

    if context.line[context.position].type not in Types.KEYWORD:
        raise syntax_exception.UnknownKeywordException(
            context.exception_context, context.line[context.position].value
        )

    namespace = context.line[context.position].namespace
    assert namespace, "Internal error: Cannot have a keyword without a namespace"
    action = context.dispatch[namespace](context)

    if isinstance(value, (Boolean, Expression)):
        return ConditionalStatement(value, cast(SceneAction, action))

    raise type_exception.UnexpectedTypeException(
        context.exception_context, [Boolean.__name__, Expression.__name__]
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


def parse_for(context: StatementParseContext) -> ForStatement:
    target = parse_identifier(context)

    # Consume FROM
    if context.line[context.position].value != SceneKeywords.FROM:
        raise syntax_exception.MissingKeywordException(
            context.exception_context, SceneKeywords.FROM
        )
    context.position += 1

    start = parse_number(context, 1)

    # Consume THEN
    if context.line[context.position].value != SceneKeywords.TO:
        raise syntax_exception.MissingKeywordException(
            context.exception_context, SceneKeywords.TO
        )
    context.position += 1

    end = parse_number(context, 1)

    return ForStatement(target, start, end)


def parse_while(context: StatementParseContext) -> WhileStatement:

    condition = parse_value(context)

    value = condition.value

    if isinstance(value, Expression):
        inner_value = value.value

        if not isinstance(inner_value, (ComparisonExpression, ExpressionValue)):
            raise syntax_exception.InvalidConditionException(context.exception_context)

        if isinstance(inner_value, ExpressionValue) and not isinstance(
            inner_value.value, Boolean
        ):
            raise syntax_exception.InvalidConditionException(context.exception_context)

    elif not isinstance(value, Boolean):
        raise syntax_exception.InvalidConditionException(context.exception_context)

    return WhileStatement(value)


def parse_end(context: StatementParseContext) -> EndStatement:
    return EndStatement()


def parse_then(context: StatementParseContext) -> NoReturn:
    raise syntax_exception.InvalidKeywordException(
        context.exception_context, SceneKeywords.THEN
    )


def parse_from(context: StatementParseContext) -> NoReturn:
    raise syntax_exception.InvalidKeywordException(
        context.exception_context, SceneKeywords.FROM
    )


def parse_to(context: StatementParseContext) -> NoReturn:
    raise syntax_exception.InvalidKeywordException(
        context.exception_context, SceneKeywords.TO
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
        | CastStatement
        | ForStatement
        | WhileStatement
        | EndStatement,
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
    SceneKeywords.FOR: parse_for,
    SceneKeywords.FROM: parse_from,
    SceneKeywords.TO: parse_to,
    SceneKeywords.WHILE: parse_while,
    SceneKeywords.END: parse_end,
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
