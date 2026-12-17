
import json
from pathlib import Path
from collections import Counter, deque


# ==================================================
# 1. Project configuration
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DBT_PROJECT_PATH = PROJECT_ROOT / "dbt_project"

TARGET_PATH = DBT_PROJECT_PATH / "target"

MANIFEST_PATH = TARGET_PATH / "manifest.json"

RUN_RESULTS_PATH = TARGET_PATH / "run_results.json"

DBT_LOG_PATH = DBT_PROJECT_PATH / "logs" / "dbt.log"


# ==================================================
# 2. Read dbt artifacts
# ==================================================

def load_json_file(file_path):

    if not file_path.is_file():
        raise FileNotFoundError(
            f"dbt artifact not available: {file_path.name}. "
            "Execute a dbt command to generate it."
        )

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def get_manifest():
    return load_json_file(MANIFEST_PATH)


def get_run_results():
    return load_json_file(RUN_RESULTS_PATH)


# ==================================================
# 3. Get latest execution summary
# ==================================================

def get_dbt_run_summary():

    artifact = get_run_results()

    results = artifact.get("results", [])

    status_counts = Counter(
        result.get("status", "unknown")
        for result in results
    )

    metadata = artifact.get("metadata", {})

    return {
        "generated_at": metadata.get("generated_at"),
        "invocation_id": metadata.get("invocation_id"),
        "dbt_version": metadata.get("dbt_version"),
        "command": artifact.get("args", {}).get("which"),
        "elapsed_seconds": artifact.get("elapsed_time"),
        "total_nodes": len(results),
        "status_counts": dict(status_counts),
        "source": "run_results.json"
    }


# ==================================================
# 4. Get execution details
# ==================================================

def get_dbt_execution_details():

    artifact = get_run_results()

    execution_details = []

    for result in artifact.get("results", []):

        unique_id = result.get("unique_id", "")

        execution_details.append({
            "unique_id": unique_id,
            "name": unique_id.split(".")[-1],
            "resource_type": unique_id.split(".")[0],
            "status": result.get("status"),
            "execution_seconds": result.get(
                "execution_time", 0
            ),
            "message": result.get("message"),
            "failures": result.get("failures")
        })

    return execution_details


# ==================================================
# 5. Get failed models
# ==================================================

def get_failed_dbt_models():

    results = get_dbt_execution_details()

    return [
        result
        for result in results
        if result["resource_type"] == "model"
        and result["status"] in ("error", "fail")
    ]


# ==================================================
# 6. Get failed data quality tests
# ==================================================

def get_failed_dbt_tests():

    results = get_dbt_execution_details()

    return [
        result
        for result in results
        if result["resource_type"] == "test"
        and result["status"] in ("fail", "error")
    ]


# ==================================================
# 7. Get data quality warnings
# ==================================================

def get_dbt_warnings():

    results = get_dbt_execution_details()

    return [
        result
        for result in results
        if result["status"] == "warn"
    ]


# ==================================================
# 8. Get slow dbt models
# ==================================================

def get_slow_dbt_models(
    threshold_seconds=10,
    limit=10
):

    if threshold_seconds <= 0:
        raise ValueError("Threshold must be positive.")

    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100.")

    results = get_dbt_execution_details()

    slow_models = [
        result
        for result in results
        if result["resource_type"] == "model"
        and result["status"] == "success"
        and (result["execution_seconds"] or 0)
        >= threshold_seconds
    ]

    return sorted(
        slow_models,
        key=lambda item: item["execution_seconds"],
        reverse=True
    )[:limit]


# ==================================================
# 9. Get model lineage
# ==================================================

def get_dbt_model_lineage(model_name):

    manifest = get_manifest()

    nodes = manifest.get("nodes", {})

    sources = manifest.get("sources", {})

    parent_map = manifest.get("parent_map", {})

    child_map = manifest.get("child_map", {})

    matches = [
        node_id
        for node_id, node in nodes.items()
        if node.get("resource_type") == "model"
        and node.get("name", "").lower()
        == model_name.lower()
    ]

    if not matches:
        return {
            "status": "NOT_FOUND",
            "model_name": model_name
        }

    if len(matches) > 1:
        return {
            "status": "AMBIGUOUS",
            "matches": matches
        }

    unique_id = matches[0]

    node = nodes[unique_id]

    def describe_node(node_id):

        metadata = nodes.get(
            node_id, sources.get(node_id, {})
        )

        return {
            "unique_id": node_id,
            "name": metadata.get("name", node_id),
            "resource_type": metadata.get("resource_type"),
            "database": metadata.get("database"),
            "schema": metadata.get("schema")
        }

    def traverse(graph, start_node):

        visited = {start_node}

        queue = deque(graph.get(start_node, []))

        dependencies = []

        while queue:

            current = queue.popleft()

            if current in visited:
                continue

            visited.add(current)

            dependencies.append(
                describe_node(current)
            )

            queue.extend(graph.get(current, []))

        return dependencies

    return {
        "status": "FOUND",
        "model_name": model_name,
        "unique_id": unique_id,
        "database": node.get("database"),
        "schema": node.get("schema"),
        "materialization": node.get(
            "config", {}
        ).get("materialized"),
        "file_path": node.get("original_file_path"),
        "upstream": traverse(parent_map, unique_id),
        "downstream": traverse(child_map, unique_id)
    }


# ==================================================
# 10. Get recent dbt logs
# ==================================================

def get_recent_dbt_logs(limit=50):

    if not 1 <= limit <= 200:
        raise ValueError("Limit must be between 1 and 200.")

    if not DBT_LOG_PATH.is_file():
        raise FileNotFoundError("dbt.log is not available.")

    with DBT_LOG_PATH.open(
        "r",
        encoding="utf-8",
        errors="replace"
    ) as file:

        recent_lines = deque(file, maxlen=limit)

    return [
        line.strip()
        for line in recent_lines
    ]
