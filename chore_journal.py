from collections import defaultdict
from datetime import date
import json
import os

import requests

BASE_URL = "https://workflowy.com/api/v1"
TARGET_PATH = ["Mikey's Work", "Schedule"]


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


def export_nodes(headers: dict[str, str]) -> list[dict]:
    response = requests.get(f"{BASE_URL}/nodes-export", headers=headers, timeout=30)
    response.raise_for_status()
    return response.json()["nodes"]


def build_tree_index(nodes: list[dict]) -> dict[str | None, list[dict]]:
    children_by_parent: dict[str | None, list[dict]] = defaultdict(list)
    for node in nodes:
        children_by_parent[node.get("parent_id")].append(node)
    for children in children_by_parent.values():
        children.sort(key=lambda n: n.get("priority", 0))
    return children_by_parent


def get_mirror_origin_id(node: dict) -> str | None:
    return ((node.get("data") or {}).get("mirror") or {}).get("origin_id")


def get_children(
    node: dict,
    children_by_parent: dict[str | None, list[dict]],
) -> list[dict]:
    children = children_by_parent.get(node["id"], [])
    if children:
        return children
    origin_id = get_mirror_origin_id(node)
    if origin_id:
        return children_by_parent.get(origin_id, [])
    return []


def find_node_by_path(
    children_by_parent: dict[str | None, list[dict]],
    path: list[str],
) -> dict:
    current: dict | None = None
    for name in path:
        candidates = (
            children_by_parent.get(None, [])
            if current is None
            else get_children(current, children_by_parent)
        )
        match = next((n for n in candidates if n.get("name") == name), None)
        if match is None:
            raise ValueError(f"Node not found along path {path!r}: missing {name!r}")
        current = match
    assert current is not None
    return current


def get_text(
    node: dict,
    children_by_parent: dict[str | None, list[dict]],
    depth: int,
    ancestors: frozenset[str] = frozenset(),
) -> str:
    node_id = node["id"]
    name = node.get("name") or ""
    text = ("\t" * depth) + name + "\n"
    if node_id in ancestors:
        return text
    next_ancestors = ancestors | {node_id}
    origin_id = get_mirror_origin_id(node)
    if origin_id:
        if origin_id in ancestors:
            return text
        next_ancestors = next_ancestors | {origin_id}
    for child in get_children(node, children_by_parent):
        text += get_text(child, children_by_parent, depth + 1, next_ancestors)
    return text


def main() -> None:
    api_key = load_api_key()
    headers = {"Authorization": f"Bearer {api_key}"}

    nodes = export_nodes(headers)
    children_by_parent = build_tree_index(nodes)
    target = find_node_by_path(children_by_parent, TARGET_PATH)

    text = ""
    for child in get_children(target, children_by_parent):
        text += get_text(child, children_by_parent, 0) + "\n"

    history_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "history")
    os.makedirs(history_dir, exist_ok=True)
    file_name = f"{date.today().strftime('%y-%m-%d')}.txt"
    with open(os.path.join(history_dir, file_name), "w", encoding="utf-8") as file:
        file.write(text)


if __name__ == "__main__":
    main()
