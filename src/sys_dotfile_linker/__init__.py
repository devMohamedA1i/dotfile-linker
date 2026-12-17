"""Dotfile symlink manager."""

from .core import apply_links, plan_links, remove_links

__version__ = "0.1.0"
__all__ = ["apply_links", "plan_links", "remove_links"]
