from datetime import date
import json
import os

import requests

BASE_URL = "https://workflowy.com/api/v1"
TARGET_PATH = ["Mikey's Work", "Mikey's Problems", "Env", "QA"]


def load_api_key() -> str:
    config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
    with open(config_path, "r", encoding="utf-8") as config_file:
        config = json.load(config_file)
    api_key = config.get("api_key")
    if not api_key:
        raise ValueError(
            "Missing 'api_key' in config.json. "
            "Generate one at https://workflowy.com/api-key and add it to config.json."
        )
    return api_key


def list_nodes(headers: dict[str, str], parent_id: str = "None") -> list[dict]:
    response = requests.get(
        f"{BASE_URL}/nodes",
        headers=headers,
        params={"parent_id": parent_id},
        timeout=30,
    )
    response.raise_for_status()
    nodes = response.json()["nodes"]
    nodes.sort(key=lambda n: n.get("priority", 0))
    return nodes


def find_node_by_path(headers: dict[str, str], path: list[str]) -> dict:
    parent_id = "None"
    current: dict | None = None
    for name in path:
        children = list_nodes(headers, parent_id=parent_id)
        match = next((n for n in children if n.get("name") == name), None)
        if match is None:
            raise ValueError(f"Node not found along path {path!r}: missing {name!r}")
        current = match
        parent_id = match["id"]
    assert current is not None
    return current


def create_node(
    headers: dict[str, str],
    parent_id: str,
    name: str,
    position: str | int = "top",
) -> str:
    response = requests.post(
        f"{BASE_URL}/nodes",
        headers=headers,
        json={"parent_id": parent_id, "name": name, "position": position},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()["item_id"]


def get_node(headers: dict[str, str], node_id: str) -> dict:
    response = requests.get(f"{BASE_URL}/nodes/{node_id}", headers=headers, timeout=30)
    response.raise_for_status()
    return response.json()["node"]


def main() -> None:
    api_key = load_api_key()
    headers = {"Authorization": f"Bearer {api_key}"}

    node = find_node_by_path(headers, TARGET_PATH)
    today_name = str(date.today())
    created_id = create_node(headers, parent_id=node["id"], name=today_name, position="top")
    problems = get_node(headers, created_id)
    print(f"Created node '{problems['name']}' (id: {problems['id']})")


if __name__ == "__main__":
    main()
