from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from model.context import StatementSemanticContext

from exceptions import ExceptionContext, declaration_exception
from model.ast_nodes import ASTNode
from semantic import ASTVisitor


class SceneSemanticAnalyser(ASTVisitor):
    def __init__(self, context) -> None:
        self.context: StatementSemanticContext = context
        self.loop_stack = []
        self.ends = []

    def analyse(self, node: ASTNode) -> None:
        self.visit_node(node, self.context)
        self.create_loop_table()

    def visit_nodedeclaration(self, node):
        self.context.node_table[node.name.value.value] = node.line_number

    def visit_printstatement(self, node):
        pass

    def visit_inputstatement(self, node):
        pass

    def visit_setstatement(self, node):
        pass

    def visit_conditionalstatement(self, node):
        pass

    def visit_gotostatement(self, node):
        pass

    def visit_entryaction(self, node):
        pass

    def visit_liststatement(self, node):
        pass

    def visit_forstatement(self, node):
        self.loop_stack.append((self.context.statement_number, node))

    def visit_whilestatement(self, node):
        self.loop_stack.append((self.context.statement_number, node))

    def visit_endstatement(self, node):
        self.ends.append((self.context.statement_number, node))

    def create_loop_table(self):
        if len(self.loop_stack) > len(self.ends):
            unmatched = self.loop_stack[-1][1]
            exception_context = ExceptionContext(unmatched.file, unmatched.line_number)
            raise declaration_exception.NoEndUsedWithLoop(exception_context)
        elif len(self.loop_stack) < len(self.ends):
            unmatched = self.ends[-1][1]
            exception_context = ExceptionContext(unmatched.file, unmatched.line_number)
            raise declaration_exception.NoLoopUsedWithEnd(exception_context)

        while self.loop_stack != []:
            self.context.loop_table[self.loop_stack.pop()[0]] = self.ends.pop()[0]
