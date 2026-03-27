from __future__ import annotations


SUPPORTED_TASK_TYPES = [
    "capture_source",
    "extract_terms",
    "extract_facts",
    "build_relations",
    "build_timeline",
    "recompute_object",
]


def get_supported_task_types() -> list[str]:
    return SUPPORTED_TASK_TYPES.copy()

