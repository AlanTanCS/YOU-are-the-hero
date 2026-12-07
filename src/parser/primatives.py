from model.ast_nodes.primatives import Boolean, Identifier, Integer, String
from model.story_token import Token
from model.syntax import BooleanLiteral
from model.value_types import Types


def parse_primative(
    token: Token,
) -> Identifier | Integer | String | Boolean:
    if token.type == Types.VARIABLE:
        return Identifier(token.value)
    if token.type == Types.INTEGER:
        return Integer(int(token.value))
    if token.type == Types.STRING:
        return String(token.value)
    if token.type == Types.BOOLEAN:
        return Boolean(BooleanLiteral(token.value))
    raise RuntimeError(
        "Internal error: Should not have a non primative type at this point"
    )
