import json
import os

from sys_dotfile_linker import apply_links, plan_links, remove_links
from sys_dotfile_linker.cli import main


def make_mapping(tmp_path):
    src = tmp_path / "repo" / "bashrc"
    src.parent.mkdir()
    src.write_text('alias ll="ls -l"\n')
    target = tmp_path / "home" / ".bashrc"
    target.parent.mkdir()
    target.write_text("old content\n")
    return {str(src): str(target)}


def test_backup_conflict_then_linked(tmp_path):
    mapping = make_mapping(tmp_path)
    plan = plan_links(mapping)
    assert plan[0]["status"] == "conflict-file"
    apply_links(mapping)
    target = list(mapping.values())[0]
    assert os.path.islink(target)
    assert (tmp_path / "home" / ".bashrc.bak").read_text() == "old content\n"
    assert plan_links(mapping)[0]["status"] == "linked"
    removed = remove_links(mapping)
    assert removed["removed"] == [target]


def test_cli(capsys):
    assert main(["--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["plan_after"][0]["status"] == "linked"
