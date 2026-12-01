from exceptions import syntax_exception
from model.ast_nodes.collections import ListLiteral
from model.context import StatementParseContext
from model.value_types import Types
from parser.expressions import parse_expression
from parser.primatives import parse_primative


def parse_list_literal(context: StatementParseContext) -> ListLiteral:
    out = []
    while context.position < len(context.line):
        if context.line[context.position].type == Types.LIST_START:
            context.position += 1
            nested_list = parse_list_literal(context)
            out.append(nested_list)
        elif context.line[context.position].type == Types.LIST_END:
            return ListLiteral(out)
        elif context.line[context.position].type in (
            Types.STRING,
            Types.INTEGER,
            Types.VARIABLE,
        ):
            out.append(parse_primative(context.line[context.position]))
        elif context.line[context.position].type == Types.EXPRESSION_START:
            expr = parse_expression(context)
            context.position -= 1
            out.append(expr)
        else:
            raise syntax_exception.InvalidListException(context.exception_context)
        context.position += 1

    raise syntax_exception.InvalidListException(context.exception_context)
