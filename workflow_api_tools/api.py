import json
import os

import requests

BASE_URL = "https://workflowy.com/api/v1"
DEFAULT_CONFIG_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "config.json",
)


def load_api_key(config_path: str | None = None) -> str:
    path = config_path or DEFAULT_CONFIG_PATH
    with open(path, "r", encoding="utf-8") as config_file:
        config = json.load(config_file)
    api_key = config.get("api_key")
    if not api_key:
        raise ValueError(
            "Missing 'api_key' in config.json. "
            "Generate one at https://workflowy.com/api-key and add it to config.json."
        )
    return api_key


def get_auth_headers(
    api_key: str | None = None,
    config_path: str | None = None,
) -> dict[str, str]:
    token = api_key if api_key is not None else load_api_key(config_path)
    return {"Authorization": f"Bearer {token}"}


def export_nodes(headers: dict[str, str]) -> list[dict]:
    response = requests.get(f"{BASE_URL}/nodes-export", headers=headers, timeout=30)
    response.raise_for_status()
    return response.json()["nodes"]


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

