"""Move notebooks from an older workbench volume into the project folder.

Older versions of the workbench kept notebooks on the Docker volume, in
/data/notebooks. Now Zeppelin reads and writes them in the project folder
zeppelin/notebooks (mounted at /notebooks). On the first start after the
update this script moves the old notebooks there, once:

- same code as the notebook already in the project: nothing to do
- a new notebook: copied as it is
- clashes with a project notebook (same name or same note id, for example
  your edited "Start Here"): copied as "<name> (mine)" with a new note id

Afterwards the old folder is renamed to /data/notebooks-before-move, as a
backup, so this runs only once.
"""

import json
import random
import shutil
import string
from pathlib import Path

OLD = Path("/data/notebooks")
BACKUP = Path("/data/notebooks-before-move")
NEW = Path("/notebooks")


def split(file: Path) -> tuple[str, str]:
    """'Start Here_2STARTHER.zpln' -> ('Start Here', '2STARTHER')."""
    name, _, note_id = file.stem.rpartition("_")
    return name, note_id


def code(file: Path) -> list:
    """What a notebook says, without outputs, run times or status."""
    try:
        note = json.loads(file.read_text(encoding="utf-8"))
        return [(p.get("title"), p.get("text")) for p in note.get("paragraphs", [])]
    except (OSError, ValueError):
        return [None]


def notebooks(folder: Path) -> list[Path]:
    return sorted(
        p for p in folder.rglob("*.zpln")
        if ".git" not in p.relative_to(folder).parts
    )


def main() -> None:
    if not OLD.is_dir():
        return
    old_files = notebooks(OLD)
    used_ids = {split(p)[1] for p in notebooks(NEW)}

    for old in old_files:
        rel = old.relative_to(OLD)
        name, note_id = split(old)
        folder = NEW / rel.parent
        same_name = [p for p in folder.glob("*.zpln") if split(p)[0] == name]

        if same_name and code(same_name[0]) == code(old):
            print(f'Notebook "{rel.parent / name}": already in the project, nothing to move')
            continue

        if not same_name and note_id not in used_ids:
            target = NEW / rel
        else:
            # Give it a new name and a new note id, so Zeppelin can load both.
            new_name, n = f"{name} (mine)", 1
            while any(split(p)[0] == new_name for p in folder.glob("*.zpln")):
                n += 1
                new_name = f"{name} (mine {n})"
            note_id = "2" + "".join(random.choices(string.ascii_uppercase + string.digits, k=8))
            while note_id in used_ids:
                note_id = "2" + "".join(random.choices(string.ascii_uppercase + string.digits, k=8))
            note = json.loads(old.read_text(encoding="utf-8"))
            note["id"], note["name"] = note_id, new_name
            target = folder / f"{new_name}_{note_id}.zpln"
            folder.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(note, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            used_ids.add(note_id)
            print(f'Notebook "{rel.parent / name}": moved to the project as "{new_name}"')
            continue

        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(old, target)
        used_ids.add(note_id)
        print(f'Notebook "{rel.parent / name}": moved to the project')

    backup, n = BACKUP, 1
    while backup.exists():
        n += 1
        backup = BACKUP.with_name(f"{BACKUP.name}-{n}")
    OLD.rename(backup)
    if old_files:
        print(f"Old notebook folder kept as a backup in {backup}")


if __name__ == "__main__":
    main()
