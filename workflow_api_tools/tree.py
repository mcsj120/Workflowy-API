from collections import defaultdict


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


def find_node_in_tree(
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


def format_node_tree(
    node: dict,
    children_by_parent: dict[str | None, list[dict]],
    depth: int = 0,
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
        text += format_node_tree(child, children_by_parent, depth + 1, next_ancestors)
    return text

