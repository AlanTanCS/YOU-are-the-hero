from enum import StrEnum


class SceneKeywords(StrEnum):
    PRINT = "PRINT"
    IF = "IF"
    THEN = "THEN"
    GOTO = "GOTO"
    INPUT = "INPUT"
    SET = "SET"
    NODE = "NODE"
    SCENE = "SCENE"
    COMBAT = "COMBAT"
    CAST = "CAST"
    FOR = "FOR"
    FROM = "FROM"
    TO = "TO"
    WHILE = "WHILE"
    END = "END"


class EntryKeywords(StrEnum):
    SCENE_LIST = "SCENE_LIST"
    COMBAT_LIST = "COMBAT_LIST"
    GLOBAL = "GLOBAL"


class ListKeywords(StrEnum):
    GET = "GET"
    SET = "SET"
    INSERT = "INSERT"
    REMOVE = "REMOVE"
    LENGTH = "LENGTH"


class Namespace(StrEnum):
    SCENE = "SCENE"
    ENTRY = "ENTRY"
    LIST = "LIST"


class GotoType(StrEnum):
    NODE = "NODE"
    SCENE = "SCENE"
    COMBAT = "COMBAT"


class ComparisonOperators(StrEnum):
    EQUALS = "=="
    GREATER = ">"
    LESS = "<"


class AdditiveOperators(StrEnum):
    ADD = "+"


class MultiplicationOperators(StrEnum):
    MULT = "*"
    DIV = "/"
    MOD = "%"


class UnaryOperators(StrEnum):
    NEGATION = "-"


class TypeCasts(StrEnum):
    INTEGER = "INTEGER"
    STRING = "STRING"


class BooleanLiteral(StrEnum):
    TRUE = "TRUE"
    FALSE = "FALSE"


KEYWORD_ENUMS = (
    SceneKeywords,
    EntryKeywords,
    ListKeywords,
)
