"""Offline, side-effect-free request validation and build-plan generation."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")
REQUEST_VERSION = "linux-distro-build-request.v1"


class PlanError(ValueError):
    """Raised when a build request or source lock is invalid."""


def _validate_lock(data: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise PlanError("source lock must be an object")
    if data.get("schema_version") != "linux-distro-source-lock.v1":
        raise PlanError("unsupported source-lock schema_version")

    sources = data.get("sources")
    if not isinstance(sources, dict):
        raise PlanError("source lock must contain a sources object")

    for name in ("stage3", "prefix", "recovery", "ota"):
        item = sources.get(name)
        if not isinstance(item, dict):
            raise PlanError(f"source lock is missing {name}")
        if not COMMIT_RE.fullmatch(str(item.get("commit", ""))):
            raise PlanError(f"{name} source must use a full immutable commit SHA")
        if not str(item.get("repository", "")).startswith("https://github.com/"):
            raise PlanError(f"{name} source repository must be an HTTPS GitHub URL")

    return data


def load_lock(path: str | Path) -> dict[str, Any]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PlanError(f"cannot read source lock: {exc}") from exc
    return _validate_lock(data)


def make_plan(request: dict[str, Any], lock: dict[str, Any]) -> dict[str, Any]:
    lock = _validate_lock(lock)
    if request.get("schema_version") != REQUEST_VERSION:
        raise PlanError(f"schema_version must be {REQUEST_VERSION}")

    target = request.get("target")
    if not isinstance(target, dict):
        raise PlanError("target must be an object")

    required = ("distro", "release", "architecture")
    for key in required:
        if not isinstance(target.get(key), str) or not target[key].strip():
            raise PlanError(f"target.{key} must be a non-empty string")

    profile = request.get("profile", "headless-minimal")
    if not isinstance(profile, str) or not profile.strip():
        raise PlanError("profile must be a non-empty string")

    use_prefix = request.get("use_prefix", False)
    if not isinstance(use_prefix, bool):
        raise PlanError("use_prefix must be a boolean")

    sources = lock["sources"]
    steps = [
        {
            "id": "stage3",
            "operation": "rootfs-bootstrap",
            "source": sources["stage3"]["repository"],
            "commit": sources["stage3"]["commit"],
            "execution": "not-implemented",
        }
    ]
    if use_prefix:
        steps.append(
            {
                "id": "prefix",
                "operation": "distro-native-prefix-construction",
                "target": {
                    "distro": target["distro"],
                    "release": target["release"],
                    "architecture": target["architecture"],
                },
                "source": sources["prefix"]["repository"],
                "commit": sources["prefix"]["commit"],
                "requires_input": "verified-stage3-artifact-digest",
                "adapter_status": "not-implemented",
                "execution": "not-implemented",
            }
        )

    return {
        "schema_version": "linux-distro-build-plan.v1",
        "status": "planned",
        "execution_available": False,
        "target": {
            "distro": target["distro"],
            "release": target["release"],
            "architecture": target["architecture"],
            "profile": profile,
        },
        "steps": steps,
        "downstream_lanes": {
            "recovery": {
                "source_commit": sources["recovery"]["commit"],
                "requires": "qualified-rootfs-and-kernel-inputs",
                "automatic": False,
            },
            "ota": {
                "source_commit": sources["ota"]["commit"],
                "requires": "qualified-and-authenticated-release-artifact",
                "automatic": False,
            },
        },
        "safety": {
            "performed_build": False,
            "network_accessed": False,
            "host_modified": False,
            "signing_or_publication": False,
            "device_update": False,
        },
    }
