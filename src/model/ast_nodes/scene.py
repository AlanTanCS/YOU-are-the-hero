from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING

from model.ast_nodes import ASTNode
from model.syntax import TypeCasts

if TYPE_CHECKING:
    from model.ast_nodes.entry import EntryAction
    from model.ast_nodes.listnodes import ListStatement
    from model.ast_nodes.primatives import Identifier, Name
    from model.ast_nodes.values import Comparison, Value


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
    comparison: Comparison
    action: SceneAction


class GotoType(StrEnum):
    NODE = "NODE"
    SCENE = "SCENE"
    COMBAT = "COMBAT"


@dataclass
class GotoStatement(ASTNode):
    type: GotoType
    target: Identifier


@dataclass
class CastStatement(ASTNode):
    target: Value
    type: TypeCasts
