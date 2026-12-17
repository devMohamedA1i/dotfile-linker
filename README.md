# sys-dotfile-linker

Declarative symlink manager for dotfiles with conflict backup, wrong-link repair, and rollback on failure. Built with Python for systems utilities, schedulers, and process management, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Dotfiles-as-symlinks break when targets already exist with local edits. This linker plans per-entry status (linked/conflict/missing), backs up conflicts, and rolls back partial applies.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Demo linking with backup:

```bash
sys-dotfile-linker --json
```

3. Python API:

```bash
python3 -c "from sys_dotfile_linker import plan_links; print(plan_links({'src': 'dst'}))"
```

## Architecture

Planning classifies each target: correct symlink → skip, wrong link → replace, real file → copy to `.bak` then link, missing source → error. Apply wraps mutations so failures unlink any links created in that run.

## Usage

```python
from sys_dotfile_linker import apply_links

result = apply_links({"~/dotfiles/bashrc": "~/.bashrc"})
print(result["backups"])
```

CLI flags: `--remove` and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
