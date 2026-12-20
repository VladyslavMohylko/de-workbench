"""Set the default options of Zeppelin's interpreters (the paragraph types).

Every interpreter folder has an interpreter-setting.json file with its defaults.
Zeppelin reads those files when it starts, so we adjust them just before that.
"""

import json
import os
from pathlib import Path

INTERPRETERS = Path("/opt/zeppelin/interpreter")


def set_defaults(folder, values, group=None, extra=None):
    """Change default values in one interpreter's settings file.

    "extra" holds options that Zeppelin knows but that are missing from the file.
    """
    path = INTERPRETERS / folder / "interpreter-setting.json"
    settings = json.loads(path.read_text())
    for interpreter in settings:
        if group:
            interpreter["group"] = group
        for name, value in values.items():
            if name in interpreter["properties"]:
                interpreter["properties"][name]["defaultValue"] = value
        for name, value in (extra or {}).items():
            interpreter["properties"][name] = {
                "propertyName": name, "defaultValue": value, "description": "", "type": "string",
            }
    path.write_text(json.dumps(settings, indent=2))


# %python: use the environment that "pip install" installs into.
# IPython mode does not work with Python 3.14 yet, so it is switched off.
set_defaults("python", {
    "zeppelin.python": "/opt/venv/bin/python",
    "zeppelin.python.useIPython": False,
})

# %sh: allow 30 minutes instead of 1, because "pip install" can be slow.
set_defaults("sh", {"shell.command.timeout.millisecs": "1800000"})

# %postgres: Zeppelin's general database interpreter ("jdbc"), renamed and
# connected to our database using the same PG* variables psycopg2 reads.
env = os.environ
set_defaults("postgres", group="postgres", values={
    "default.url": "jdbc:postgresql://{}:{}/{}".format(
        env.get("PGHOST", "postgres"),
        env.get("PGPORT", "5432"),
        env.get("PGDATABASE", "workbench"),
    ),
    "default.user": env.get("PGUSER", "engineer"),
    "default.password": env.get("PGPASSWORD", "engineer"),
}, extra={
    # Test a connection before using it, and open a new one if it is dead. Otherwise the
    # first SQL paragraph after a database restart would fail.
    "default.testOnBorrow": "true",
    "default.validationQuery": "SELECT 1",
})
