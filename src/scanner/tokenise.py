import re
from collections.abc import Callable

from exceptions import ExceptionContext, reference_exception, syntax_exception
from model.story_token import Token
from model.syntax import (
    KEYWORD_ENUMS,
    AdditiveOperators,
    ComparisonOperators,
    MultiplicationOperators,
    Namespace,
    TypeCasts,
    UnaryOperators,
)
from model.value_types import Types


def strip_qualified_name(keyword: str) -> str:
    return keyword.split(".")[-1]


def get_qualified_name(
    exception_context: ExceptionContext, keyword: str
) -> list[Namespace]:
    try:
        return [Namespace(i) for i in keyword.split(".")[:-1]]
    except ValueError as exception:
        raise reference_exception.NamespaceNotFoundException(
            exception_context, exception.args[0]
        )


def is_keyword(value: str) -> bool:
    for enum in KEYWORD_ENUMS:
        try:
            enum(value)
            return True
        except ValueError:
            continue
    return False


def scan_string(
    lexeme: str, namespace: Namespace, exception_context: ExceptionContext
) -> Token:
    return Token(Types.STRING, lexeme[1:-1])


def scan_integer(
    lexeme: str, namespace: Namespace, exception_context: ExceptionContext
) -> Token:
    return Token(Types.INTEGER, lexeme)


def scan_boolean(
    lexeme: str, namespace: Namespace, exception_context: ExceptionContext
) -> Token:
    return Token(Types.BOOLEAN, lexeme)


def scan_keyword_identifier(
    lexeme: str, namespace: Namespace, exception_context: ExceptionContext
) -> Token:
    # Is type used for CAST
    if lexeme in TypeCasts:
        return Token(Types.TYPE, lexeme)

    # Has qualified name
    if "." in lexeme:
        # new namespace
        namespace = get_qualified_name(exception_context, lexeme)[-1]
        lexeme = strip_qualified_name(lexeme)

    # Is keyword
    if is_keyword(lexeme):
        return Token(Types.KEYWORD, lexeme, namespace)

    # Is identifier
    return Token(Types.VARIABLE, lexeme)


def scan_lexpr_paren(
    lexeme: str, namespace: Namespace, exception_context: ExceptionContext
) -> Token:
    return Token(Types.EXPRESSION_START, lexeme)


def scan_rexpr_paren(
    lexeme: str, namespace: Namespace, exception_context: ExceptionContext
) -> Token:
    return Token(Types.EXPRESSION_END, lexeme)


def scan_llist_paren(
    lexeme: str, namespace: Namespace, exception_context: ExceptionContext
) -> Token:
    return Token(Types.LIST_START, lexeme)


def scan_rlist_paren(
    lexeme: str, namespace: Namespace, exception_context: ExceptionContext
) -> Token:
    return Token(Types.LIST_END, lexeme)


def scan_unary_op(
    lexeme: str, namespace: Namespace, exception_context: ExceptionContext
) -> Token:
    return Token(Types.UNARY_OPERATOR, UnaryOperators(lexeme))


def scan_add_op(
    lexeme: str, namespace: Namespace, exception_context: ExceptionContext
) -> Token:
    return Token(Types.ADDITIVE_OPERATOR, AdditiveOperators(lexeme))


def scan_mult_op(
    lexeme: str, namespace: Namespace, exception_context: ExceptionContext
) -> Token:
    return Token(Types.MULTIPLICATION_OPERATOR, MultiplicationOperators(lexeme))


def scan_comparison_op(
    lexeme: str, namespace: Namespace, exception_context: ExceptionContext
) -> Token:
    return Token(Types.COMPARISON_OPERATOR, ComparisonOperators(lexeme))


lexeme_table: dict[str, Callable[[str, Namespace, ExceptionContext], Token]] = {
    "STRING": scan_string,
    "INTEGER": scan_integer,
    "BOOLEAN": scan_boolean,
    "IDENTIFIER": scan_keyword_identifier,
    "LEXPR_PAREN": scan_lexpr_paren,
    "REXPR_PAREN": scan_rexpr_paren,
    "LLIST_PAREN": scan_llist_paren,
    "RLIST_PAREN": scan_rlist_paren,
    "UNARY_OPERATOR": scan_unary_op,
    "MULT_OP": scan_mult_op,
    "ADDITIVE_OPERATOR": scan_add_op,
    "COMPARISON_OPERATOR": scan_comparison_op,
}

TOKEN_RE = re.compile(
    r"(?P<SPACE>\s+)"
    r'|(?P<STRING>"[^"\n]*")'
    r"|(?P<INTEGER>\d+)"
    r"|(?P<BOOLEAN>TRUE|FALSE)"
    r"|(?P<IDENTIFIER>[A-Za-z_]\w*(?:\.\w+)*)"
    r"|(?P<LEXPR_PAREN>\()|(?P<REXPR_PAREN>\))"
    r"|(?P<LLIST_PAREN>\[)|(?P<RLIST_PAREN>\])"
    r"|(?P<UNARY_OPERATOR>-)"
    r"|(?P<MULT_OP>[/*%])"
    r"|(?P<ADDITIVE_OPERATOR>\+)"
    r"|(?P<COMPARISON_OPERATOR>==|>|<)"
    r"|(?P<DELIMITER>,)"
    r"|(?P<UNKNOWN>.)"
)


def tokenise(
    line: str, namespace: Namespace, exception_context: ExceptionContext
) -> list[Token]:
    token_list = []
    position = 0
    while position < len(line):
        match = TOKEN_RE.match(line, position)
        assert match and match.lastgroup, (
            "Internal error: Was not able to determine match"
        )
        position = match.end()

        if match.lastgroup == "UNKNOWN":
            raise syntax_exception.UnexpectedToken(exception_context, match.group())

        if match.lastgroup in ("SPACE", "DELIMITER"):
            continue

        token = lexeme_table[match.lastgroup](
            match.group(), namespace, exception_context
        )
        token_list.append(token)

    return token_list
