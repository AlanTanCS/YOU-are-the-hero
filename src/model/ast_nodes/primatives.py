from dataclasses import dataclass

from model.ast_nodes import ASTNode
from model.syntax import BooleanLiteral


@dataclass
class Identifier(ASTNode):
    value: str


@dataclass
class Name(ASTNode):
    value: Identifier


@dataclass
class Integer(ASTNode):
    value: int


@dataclass
class String(ASTNode):
    value: str


@dataclass
class Boolean(ASTNode):
    value: BooleanLiteral


@dataclass
class Null(ASTNode):
    value: None
