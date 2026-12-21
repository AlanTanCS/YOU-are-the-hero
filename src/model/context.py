from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Generic, TypeVar

from exceptions import ExceptionContext
from model.ast_nodes import ASTNode
from model.ast_nodes.entry import EntryAction
from model.ast_nodes.listnodes import ListStatement
from model.ast_nodes.primatives import Boolean, Integer
from model.ast_nodes.scene import NodeDeclaration, SceneAction
from model.ast_nodes.values import Expression
from model.story import Story
from model.story_token import Token
from model.syntax import Namespace
from semantic.dispatcher import SemanticDispatcher

T = TypeVar("T", bound=ASTNode)


@dataclass
class StatementExecutionContext(Generic[T]):
    exception_context: ExceptionContext
    story: Story
    statement: T
    loop_stack: list
    statement_number: int
    dispatch: Callable[[StatementExecutionContext], None | ASTNode | int | str]


@dataclass
class ForContext:
    statement_number: int
    variable: str
    end: Integer


@dataclass
class WhileContext:
    statement_number: int
    condition: Expression | Boolean


@dataclass
class StatementParseContext:
    exception_context: ExceptionContext
    line: list[Token]
    dispatch: dict[
        Namespace,
        Callable[
            [StatementParseContext],
            EntryAction | ListStatement | SceneAction | NodeDeclaration,
        ],
    ]
    position: int = 0


@dataclass
class StatementSemanticContext:
    statement_number = -1
    global_declarations: dict[str, list[int]] = field(default_factory=dict)
    scene_list: list[str] = field(default_factory=list)
    combat_list: list[str] = field(default_factory=list)
    global_variable_table: dict[str, ASTNode] = field(default_factory=dict)
    node_table: dict[str, int] = field(default_factory=dict)
    variable_table: dict[str, ASTNode] = field(default_factory=dict)
    loop_table: dict[int, int] = field(default_factory=dict)
    dispatcher: SemanticDispatcher | None = None
