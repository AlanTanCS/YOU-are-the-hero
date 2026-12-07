from collections.abc import Callable

from model.ast_nodes import ASTNode
from model.ast_nodes.collections import ListLiteral
from model.ast_nodes.primatives import Integer, String
from model.ast_nodes.scene import (
    CastStatement,
    ConditionalStatement,
    GotoStatement,
    GotoType,
    InputStatement,
    PrintStatement,
    SetStatement,
)
from model.context import StatementExecutionContext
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
    operands = context.statement.comparison.operands
    operators = context.statement.comparison.operators

    if len(operands) == 1 and operands[0].value == BooleanLiteral.FALSE:
        return

    for operand in range(1, len(operands)):
        lhs = operands[operand - 1]
        if not resolve_binary_operation(
            lhs,
            operands[operand],
            operators[operand - 1],
            variables,
            context,
        ):
            # Condition failed
            return

    context.statement = context.statement.action
    return context.dispatch(context)


def handle_goto(context: StatementExecutionContext) -> int | str:
    assert context.story.scene_info, "Internal Error: No scene info"

    type = context.statement.type
    target = context.statement.target.value

    if type == GotoType.SCENE:
        return target
    if type == GotoType.NODE:
        return context.story.scene_info.node_table[target]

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


keyword_table: dict[
    type[(ASTNode)], Callable[[StatementExecutionContext], None | ASTNode | int | str]
] = {
    PrintStatement: handle_print,
    ConditionalStatement: handle_conditional,
    GotoStatement: handle_goto,
    InputStatement: handle_input,
    SetStatement: handle_set,
    CastStatement: handle_cast,
}


def handle_scene_keyword(
    context: StatementExecutionContext,
) -> None | ASTNode | int | str:
    # TODO Add Cast statement
    # Remove the outer SceneAction
    context.statement = context.statement.action
    return keyword_table[type(context.statement)](context)
