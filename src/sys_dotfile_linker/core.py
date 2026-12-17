"""Declarative symlink manager for dotfiles with conflict backup and rollback."""

from __future__ import annotations

import os
import shutil
from pathlib import Path


def _status(source, target):
    source, target = Path(source), Path(target)
    if target.is_symlink():
        link_target = os.readlink(target)
        resolved = (
            Path(link_target) if os.path.isabs(link_target) else (target.parent / link_target)
        )
        return "linked" if resolved.resolve() == source.resolve() else "wrong-link"
    if target.exists():
        return "conflict-file"
    if not source.exists():
        return "missing-source"
    return "missing"


def plan_links(mapping):
    """mapping: {source: target} -> per-target status + action."""
    plan = []
    for source, target in (mapping or {}).items():
        status = _status(source, target)
        action = {
            "linked": "skip",
            "wrong-link": "replace-link",
            "conflict-file": "backup-and-link",
            "missing-source": "error",
            "missing": "link",
        }[status]
        plan.append(
            {"source": str(source), "target": str(target), "status": status, "action": action}
        )
    return plan


def apply_links(mapping, backup_suffix=".bak"):
    plan = plan_links(mapping)
    applied = []
    backups = []
    created_links = []
    try:
        for entry in plan:
            source, target = Path(entry["source"]), Path(entry["target"])
            if entry["action"] == "error":
                raise FileNotFoundError(f"source missing: {source}")
            if entry["action"] == "skip":
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            if entry["action"] == "backup-and-link":
                backup = target.with_name(target.name + backup_suffix)
                if backup.exists() or backup.is_symlink():
                    backup.unlink()
                shutil.copyfile(target, backup) if target.is_file() else None
                if target.is_dir() and not target.is_symlink():
                    shutil.copytree(target, backup)
                target.unlink() if target.is_file() or target.is_symlink() else shutil.rmtree(
                    target
                )
                backups.append(str(backup))
            elif entry["action"] == "replace-link":
                target.unlink()
            os.symlink(source, target)
            created_links.append(target)
            applied.append(entry)
    except BaseException:
        for link in created_links:
            link.unlink(missing_ok=True)
        raise
    return {"applied": applied, "backups": backups, "plan": plan}


def remove_links(mapping):
    removed = []
    for source, target in (mapping or {}).items():
        target_path = Path(target)
        if target_path.is_symlink() and _status(source, target) == "linked":
            target_path.unlink()
            removed.append(str(target))
    return {"removed": removed}
