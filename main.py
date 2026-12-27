from datetime import date

from workflow_api_tools import (
    create_node,
    find_node_by_path,
    get_auth_headers,
    get_node,
)

TARGET_PATH = ["Mikey's Work", "Mikey's Problems", "Env", "QA"]


def main() -> None:
    headers = get_auth_headers()
    node = find_node_by_path(headers, TARGET_PATH)
    today_name = str(date.today())
    created_id = create_node(headers, parent_id=node["id"], name=today_name, position="top")
    problems = get_node(headers, created_id)
    print(f"Created node '{problems['name']}' (id: {problems['id']})")


if __name__ == "__main__":
    main()
