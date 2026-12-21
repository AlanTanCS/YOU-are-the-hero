from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from model.ast_nodes import ASTNode
from model.ast_nodes.primatives import Boolean, Null
from model.syntax import (
    AdditiveOperators,
    ComparisonOperators,
    MultiplicationOperators,
    UnaryOperators,
)

if TYPE_CHECKING:
    from model.ast_nodes.collections import ListLiteral
    from model.ast_nodes.listnodes import ListGet, ListLength
    from model.ast_nodes.primatives import Identifier, Integer, String
    from model.ast_nodes.scene import CastStatement


@dataclass
class Function(ASTNode):
    function: ListGet | ListLength | CastStatement


@dataclass
class Expression(ASTNode):
    value: (
        ExpressionValue
        | UnaryExpression
        | BinaryExpression
        | ComparisonExpression
        | Null
    )


@dataclass
class ComparisonExpression(ASTNode):
    left: UnaryExpression | BinaryExpression | ExpressionValue | ComparisonExpression
    operator: ComparisonOperators
    right: UnaryExpression | BinaryExpression | ExpressionValue | ComparisonExpression


@dataclass
class BinaryExpression(ASTNode):
    left: UnaryExpression | BinaryExpression | ExpressionValue | ComparisonExpression
    operator: AdditiveOperators | MultiplicationOperators
    right: UnaryExpression | BinaryExpression | ExpressionValue | ComparisonExpression


@dataclass
class UnaryExpression(ASTNode):
    value: (
        UnaryExpression
        | Value
        | ExpressionValue
        | BinaryExpression
        | ComparisonExpression
    )
    operator: UnaryOperators


@dataclass
class ExpressionValue(ASTNode):
    value: String | Integer | Identifier | Expression | Function | Boolean


@dataclass
class Value(ASTNode):
    value: (
        String
        | Integer
        | Identifier
        | ListLiteral
        | Expression
        | UnaryExpression
        | Boolean
    )


@dataclass
class Number(ASTNode):
    number: Integer | Expression | Identifier
