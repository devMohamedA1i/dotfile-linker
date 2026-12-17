"""CLI for sys-dotfile-linker."""

from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path

from . import __version__
from .core import apply_links, plan_links, remove_links


def build_parser():
    p = argparse.ArgumentParser(prog="sys-dotfile-linker", description="Dotfile linker demo.")
    p.add_argument("--remove", action="store_true")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    base = Path(tempfile.mkdtemp(prefix="dotfiles-demo-"))
    src = base / "repo" / "bashrc"
    src.parent.mkdir(parents=True)
    src.write_text('alias ll="ls -l"\n')
    home = base / "home"
    home.mkdir()
    target = home / ".bashrc"
    target.write_text("old local content\n")
    mapping = {str(src): str(target)}
    if args.remove:
        apply_links(mapping)
        result = remove_links(mapping)
    else:
        result = apply_links(mapping)
        result["plan_after"] = plan_links(mapping)
    print(json.dumps(result, indent=2, default=str) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
