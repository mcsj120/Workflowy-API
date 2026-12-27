from datetime import date
import os

from workflow_api_tools import (
    build_tree_index,
    export_nodes,
    find_node_in_tree,
    format_node_tree,
    get_auth_headers,
    get_children,
)

TARGET_PATH = ["Mikey's Work", "Schedule"]


def main() -> None:
    headers = get_auth_headers()
    nodes = export_nodes(headers)
    children_by_parent = build_tree_index(nodes)
    target = find_node_in_tree(children_by_parent, TARGET_PATH)

    text = "".join(
        format_node_tree(child, children_by_parent) + "\n"
        for child in get_children(target, children_by_parent)
    )

    history_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "history")
    os.makedirs(history_dir, exist_ok=True)
    file_name = f"{date.today().strftime('%y-%m-%d')}.txt"
    with open(os.path.join(history_dir, file_name), "w", encoding="utf-8") as file:
        file.write(text)


if __name__ == "__main__":
    main()
