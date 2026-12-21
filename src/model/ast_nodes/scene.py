from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from model.ast_nodes import ASTNode
from model.ast_nodes.primatives import Boolean
from model.ast_nodes.values import Expression, Number
from model.syntax import GotoType, TypeCasts

if TYPE_CHECKING:
    from model.ast_nodes.entry import EntryAction
    from model.ast_nodes.listnodes import ListStatement
    from model.ast_nodes.primatives import Identifier, Name
    from model.ast_nodes.values import Value


@dataclass
class SceneStatement(ASTNode):
    statement: NodeDeclaration | SceneAction


@dataclass
class SceneAction(ASTNode):
    action: (
        PrintStatement
        | InputStatement
        | SetStatement
        | ConditionalStatement
        | GotoStatement
        | CastStatement
        | EntryAction
        | ListStatement
        | ForStatement
        | WhileStatement
        | EndStatement
    )


@dataclass
class NodeDeclaration(ASTNode):
    name: Name


@dataclass
class PrintStatement(ASTNode):
    value: Value


@dataclass
class InputStatement(ASTNode):
    target: Identifier


@dataclass
class SetStatement(ASTNode):
    target: Identifier
    source: Value


@dataclass
class ConditionalStatement(ASTNode):
    comparison: Expression | Boolean
    action: SceneAction


@dataclass
class GotoStatement(ASTNode):
    type: GotoType
    target: Identifier


@dataclass
class CastStatement(ASTNode):
    target: Value
    type: TypeCasts


@dataclass
class ForStatement(ASTNode):
    target: Identifier
    start: Number
    end: Number


@dataclass
class WhileStatement(ASTNode):
    comparison: Expression | Boolean


@dataclass
class EndStatement(ASTNode):
    pass
