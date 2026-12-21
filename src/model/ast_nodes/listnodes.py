from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from model.ast_nodes import ASTNode
from model.ast_nodes.values import Number

if TYPE_CHECKING:
    from model.ast_nodes.collections import ListLiteral
    from model.ast_nodes.primatives import Identifier
    from model.ast_nodes.values import Value


@dataclass
class ListStatement(ASTNode):
    statement: ListGet | ListSet | ListInsert | ListRemove | ListLength


@dataclass
class ListGet(ASTNode):
    target: Identifier | ListLiteral
    index: Number


@dataclass
class ListSet(ASTNode):
    target: Identifier | ListLiteral
    index: Number
    source: Value


@dataclass
class ListInsert(ASTNode):
    target: Identifier | ListLiteral
    index: Number
    source: Value


@dataclass
class ListRemove(ASTNode):
    target: Identifier | ListLiteral
    index: Number


@dataclass
class ListLength(ASTNode):
    target: Identifier | ListLiteral
