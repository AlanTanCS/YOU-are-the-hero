from exceptions import ExceptionContext
from model.story_token import Token
from model.syntax import Namespace
from scanner.tokenise import tokenise


def scan_story_file(path: str, namespace: Namespace) -> dict[int, list[Token]]:

    line_indexes = {}
    exception_context = ExceptionContext(path)

    with open(path) as story_data:
        for i, line in enumerate(story_data):
            exception_context.line_number = i + 1
            line = line.strip()
            if line == "" or line[:2] == "//":
                continue
            line_indexes[i + 1] = tokenise(line.strip(), namespace, exception_context)

    return line_indexes
