from enum import StrEnum


class Types(StrEnum):
    STRING = "<str>"
    INTEGER = "<int>"
    BOOLEAN = "<boolean>"
    VARIABLE = "<var>"
    KEYWORD = "<keyword>"
    ADDITIVE_OPERATOR = "<additive_operator>"
    UNARY_OPERATOR = "<unary_operator>"
    MULTIPLICATION_OPERATOR = "<multiplication_operator>"
    COMPARISON_OPERATOR = "<comparison_operator>"
    EXPRESSION_START = "<expr_start>"
    EXPRESSION_END = "<expr_end>"
    LIST_START = "<list_start>"
    LIST_END = "<list_end>"
    TYPE = "<type>"
