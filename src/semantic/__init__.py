from __future__ import annotations

from dataclasses import fields, is_dataclass
from typing import TYPE_CHECKING

from model.ast_nodes import ASTNode

if TYPE_CHECKING:
    from model.context import StatementSemanticContext


class ASTVisitor:
    def visit_node(
        self, node: ASTNode, context: StatementSemanticContext | None = None
    ):
        method = getattr(self, f"visit_{type(node).__name__.lower()}", self.traverse)
        if context is not None and method != self.traverse:
            context.statement_number += 1

        # return method
        if method is not None:
            return method(node) if method != self.traverse else method(node, context)

    def traverse(self, node: ASTNode, context: StatementSemanticContext | None = None):
        if not is_dataclass(node):
            return
        for field in fields(node):
            value = getattr(node, field.name)

            if isinstance(value, list):
                for item in value:
                    self.visit_node(item, context)

            elif isinstance(value, ASTNode):
                self.visit_node(value, context)
