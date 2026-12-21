from collections.abc import Callable
from copy import copy
from typing import cast

from exceptions import type_exception
from model.ast_nodes import ASTNode
from model.ast_nodes.collections import ListLiteral
from model.ast_nodes.primatives import Boolean, Integer, String
from model.ast_nodes.scene import (
    CastStatement,
    ConditionalStatement,
    EndStatement,
    ForStatement,
    GotoStatement,
    GotoType,
    InputStatement,
    PrintStatement,
    SetStatement,
    WhileStatement,
)
from model.ast_nodes.values import ComparisonExpression, ExpressionValue
from model.context import ForContext, StatementExecutionContext, WhileContext
from model.syntax import BooleanLiteral, TypeCasts
from runtime.resolve_values import resolve_binary_operation, resolve_value


def print_list(list: ListLiteral, position: int = 1) -> int:
    for item in list.list:
        if isinstance(item, ListLiteral):
            position = print_list(item, position)
        else:
            print(f"{position}. {item.value}")
            position += 1
    return position


def handle_print(context: StatementExecutionContext) -> None:
    assert context.story.scene_info, "Internal Error: No scene info"
    # Merge local and global varaibles to resolve values
    variables = context.story.scene_info.variable_table | context.story.global_variables
    resolved_value = resolve_value(
        context.statement.value.value,
        variables,
        context,
    )

    assert isinstance(resolved_value, ListLiteral | Integer | String)
    if isinstance(resolved_value, ListLiteral):
        print_list(resolved_value)
    else:
        print(resolved_value.value)


def handle_conditional(
    context: StatementExecutionContext,
) -> None | ASTNode | int | str:
    assert context.story.scene_info, "Internal Error: No scene info"
    # Merge local and global varaibles to resolve values
    variables = context.story.scene_info.variable_table | context.story.global_variables
    comparison = context.statement.comparison.value

    # Boolean in expression
    if isinstance(comparison, ExpressionValue):
        comparison = comparison.value
        if not isinstance(comparison, Boolean):
            raise type_exception.UnexpectedTypeException(
                context.exception_context, [Boolean.__name__]
            )
        comparison = comparison.value

    # Bare boolean
    if comparison == BooleanLiteral.FALSE:
        return

    if isinstance(comparison, ComparisonExpression) and not resolve_binary_operation(
        comparison.left, comparison.right, comparison.operator, variables, context
    ):
        # Condition failed
        return

    context.statement = context.statement.action
    return context.dispatch(context)


def handle_goto(context: StatementExecutionContext) -> int | str:
    assert context.story.scene_info, "Internal Error: No scene info"

    type = context.statement.type
    target = context.statement.target.value
    loop_table = context.story.scene_info.loop_table

    if type == GotoType.SCENE:
        return target
    if type == GotoType.NODE:
        new_loop_stack = []
        new_pos = context.story.scene_info.node_table[target]
        for loop in context.loop_stack:
            if loop.statement_number < new_pos < loop_table[loop.statement_number]:
                # Jumped somewhere in the same loop
                new_loop_stack.append(loop)
        context.loop_stack[:] = new_loop_stack
        return new_pos

    raise RuntimeError("Internal Error: Cannot execute GOTO without a NODE or a SCENE")


def handle_input(context: StatementExecutionContext) -> None:
    assert context.story.scene_info, "Internal Error: No scene info"

    player_input = input()
    context.story.scene_info.variable_table[context.statement.target.value] = String(
        player_input
    )


def handle_set(context: StatementExecutionContext) -> None:
    assert context.story.scene_info, "Internal Error: No scene info"
    # Merge local and global varaibles to resolve values
    variables = context.story.scene_info.variable_table | context.story.global_variables
    target = context.statement.target.value
    source = context.statement.source.value
    context.story.scene_info.variable_table[target] = resolve_value(
        source, variables, context
    )


def handle_cast(context: StatementExecutionContext) -> ASTNode:
    assert context.story.scene_info, "Internal Error: No scene info"
    variables = context.story.scene_info.variable_table | context.story.global_variables
    resolved_value = resolve_value(
        context.statement.target.value,
        variables,
        context,
    )

    assert isinstance(resolved_value, Integer | String)
    if context.statement.type == TypeCasts.STRING:
        return String(str(resolved_value.value))
    elif context.statement.type == TypeCasts.INTEGER:
        return Integer(int(resolved_value.value))
    else:
        raise ValueError(f"Unsupported cast type: {context.statement.type}")


def handle_for(context: StatementExecutionContext) -> None:
    assert context.story.scene_info, "Internal Error: No scene info"
    variables = context.story.scene_info.variable_table | context.story.global_variables

    target = context.statement.target.value
    # Copy to not mutate when incrementing
    start = copy(resolve_value(context.statement.start, variables, context))
    end = resolve_value(context.statement.end, variables, context)

    assert isinstance(start, Integer) and isinstance(end, Integer), (
        "Internal error: Parsed non-integer"
    )

    context.story.scene_info.variable_table[target] = start
    loop_context = ForContext(context.statement_number, target, end)

    context.loop_stack.append(loop_context)


def handle_while(context: StatementExecutionContext) -> None | int:
    assert context.story.scene_info, "Internal Error: No scene info"
    # Merge local and global varaibles to resolve values
    variables = context.story.scene_info.variable_table | context.story.global_variables
    loop_table = context.story.scene_info.loop_table
    comparison = context.statement.comparison.value

    # First condition failed

    # Boolean in expression
    if isinstance(comparison, ExpressionValue):
        comparison = comparison.value
        if not isinstance(comparison, Boolean):
            raise type_exception.UnexpectedTypeException(
                context.exception_context, [Boolean.__name__]
            )
        comparison = comparison.value

    # Bare boolean
    if comparison == BooleanLiteral.FALSE:
        # failed = True
        return loop_table[context.statement_number]

    if isinstance(comparison, ComparisonExpression) and not resolve_binary_operation(
        comparison.left, comparison.right, comparison.operator, variables, context
    ):
        # Condition failed
        return loop_table[context.statement_number]

    loop_context = WhileContext(
        context.statement_number, context.statement.comparison.value
    )
    context.loop_stack.append(loop_context)


def handle_end(context: StatementExecutionContext) -> int | None:
    if len(context.loop_stack) == 0:
        # Loop stack not created, loop should be skipped
        return
    assert context.story.scene_info, "Internal Error: No scene info"
    variables = context.story.scene_info.variable_table | context.story.global_variables

    condition = False
    current_scope = context.loop_stack[-1]

    if isinstance(current_scope, ForContext):
        # Is for loop
        target = current_scope.variable
        end = current_scope.end
        variable = context.story.scene_info.variable_table[target]
        variable = cast(Integer, variable)
        variable.value += 1
        if end.value < variable.value:
            condition = True

    if isinstance(current_scope, WhileContext):
        # Is while loop
        comparison = current_scope.condition
        # Boolean in expression
        if isinstance(comparison, ExpressionValue):
            comparison = comparison.value
            if not isinstance(comparison, Boolean):
                raise type_exception.UnexpectedTypeException(
                    context.exception_context, [Boolean.__name__]
                )
            comparison = comparison.value

        # Bare boolean
        if comparison == BooleanLiteral.FALSE:
            condition = True

        if isinstance(
            comparison, ComparisonExpression
        ) and not resolve_binary_operation(
            comparison.left, comparison.right, comparison.operator, variables, context
        ):
            # Condition failed
            condition = True

    if not condition:
        # Condition not passed
        return current_scope.statement_number + 1

    # Condition passed, pop from stack
    context.loop_stack.pop()


keyword_table: dict[
    type[(ASTNode)], Callable[[StatementExecutionContext], None | ASTNode | int | str]
] = {
    PrintStatement: handle_print,
    ConditionalStatement: handle_conditional,
    GotoStatement: handle_goto,
    InputStatement: handle_input,
    SetStatement: handle_set,
    CastStatement: handle_cast,
    ForStatement: handle_for,
    WhileStatement: handle_while,
    EndStatement: handle_end,
}


def handle_scene_keyword(
    context: StatementExecutionContext,
) -> None | ASTNode | int | str:
    # Remove the outer SceneAction
    context.statement = context.statement.action
    return keyword_table[type(context.statement)](context)
