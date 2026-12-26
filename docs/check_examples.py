"""Compare the tables and examples of the docs pages with the source.

Reads the source as text and AST; imports only the standard library.
Exit status 1 on a difference.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
# values of ovos_spec_tools.SpecMessage, which this script does not import
SPEC = {"UTTERANCE": "ovos.utterance.handle",
        "LISTENER_RECORD_STARTED": "ovos.listener.record.started",
        "LISTENER_RECORD_ENDED": "ovos.listener.record.ended"}

failures = []


def check(label, documented, actual):
    print(f"compared: {label}")
    if documented != actual:
        failures.append(f"{label}\n  docs:   {documented}\n  source: {actual}")


def table(page, *header):
    """Rows of the table whose first columns are `header`, without backticks."""
    rows, inside = [], False
    for line in (ROOT / page).read_text().splitlines():
        cells = [c.strip().replace("`", "") for c in line.strip().strip("|").split("|")]
        if cells[:len(header)] == list(header):
            inside = True
        elif inside and line.startswith("|"):
            if not set(line) <= set("|:- "):
                rows.append(cells)
        elif inside:
            break
    return rows


def classes(tree):
    return {n.name: n for n in tree.body if isinstance(n, ast.ClassDef)}


def methods(cls):
    return {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}


lib = classes(ast.parse((ROOT / "ovos_simple_listener/__init__.py").read_text()))
main_tree = ast.parse((ROOT / "ovos_simple_listener/__main__.py").read_text())
project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]

init = methods(lib["SimpleListener"])["__init__"].args
names = [a.arg for a in init.args[1:]]
defaults = [ast.unparse(d) for d in init.defaults]
check("constructor parameters and defaults",
      [(r[0], r[1]) for r in table("docs/library.md", "Parameter", "Default")],
      list(zip(names, defaults)))

hooks = {name: [a.arg for a in f.args.args[1:]] for name, f in methods(lib["ListenerCallbacks"]).items()}
check("callback signatures",
      sorted(r[0] for r in table("docs/library.md", "Method", "Called when")),
      sorted(f"{name}({', '.join(args)})" for name, args in hooks.items()))

states = {t.targets[0].id: str(t.value.value) for t in lib["State"].body if isinstance(t, ast.Assign)}
check("states", dict(r[:2] for r in table("docs/architecture.md", "State", "Value")), states)

sent = []
for name, func in methods(classes(main_tree)["OVOSCallbacks"]).items():
    for node in ast.walk(func):
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "Message":
            topic = node.args[0]
            topic = topic.value if isinstance(topic, ast.Constant) else SPEC[topic.attr]
            data = "none"
            if len(node.args) > 1:
                data = node.args[1]
                if isinstance(data, ast.Name):
                    data = next(a.value for a in ast.walk(func) if isinstance(a, ast.Assign)
                                and a.targets[0].id == data.id)
                data = ast.unparse(data).replace("'", '"').replace("[utterance]", "[text]")
            sent.append((name, topic, data))
check("bus messages",
      sorted(tuple(r[:3]) for r in table("docs/bus-messages.md", "Callback", "Message")),
      sorted(sent))

wake_word = next(n.args[1].value for n in ast.walk(main_tree)
                 if isinstance(n, ast.Call) and ast.unparse(n.func).endswith(".get")
                 and n.args and ast.unparse(n.args[0]) == "'wake_word'")
keys = {r[0]: r[1] for r in table("docs/configuration.md", "Key", "Default")}
check("listener.wake_word default", keys.get("listener.wake_word"), wake_word)

for block in re.findall(r"^```json\n(.*?)^```", (ROOT / "docs/configuration.md").read_text(), re.S | re.M):
    conf = json.loads(block)
    listener = conf["listener"]
    check("configuration block and key table",
          {"listener.wake_word": listener["wake_word"],
           "listener.microphone.module": listener["microphone"]["module"],
           "listener.VAD.module": listener["VAD"]["module"],
           "stt.module": conf["stt"]["module"],
           f"hotwords.{wake_word}.module": conf["hotwords"][wake_word]["module"]},
          keys)

for page in PAGES:
    text = page.read_text()
    rel = page.relative_to(ROOT)
    for block in re.findall(r"^```python\n(.*?)^```", text, re.S | re.M):
        for node in ast.walk(ast.parse(block)):
            if isinstance(node, ast.ImportFrom) and node.module == "ovos_simple_listener":
                for alias in node.names:
                    check(f"{rel}: import {alias.name}", alias.name in lib, True)
            elif isinstance(node, ast.Call) and ast.unparse(node.func) == "SimpleListener":
                unknown = [k.arg for k in node.keywords if k.arg not in names]
                check(f"{rel}: SimpleListener arguments", unknown, [])
            elif isinstance(node, ast.ClassDef):
                for name, func in methods(node).items():
                    check(f"{rel}: override {name}", [a.arg for a in func.args.args[1:]], hooks.get(name))
    for block in re.findall(r"^```bash\n(.*?)^```", text, re.S | re.M):
        for line in block.splitlines():
            if line.startswith("uv pip install") and "-e ." not in line:
                check(f"{rel}: install line names the package", project["name"] in line.split(), True)
            elif line.startswith("ovos-"):
                check(f"{rel}: command {line}", line in project["scripts"], True)

if failures:
    print("DIFFERENCES:")
    print("\n".join(failures))
    sys.exit(1)
print("docs match the source")
