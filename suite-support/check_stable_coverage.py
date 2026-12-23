"""Cross-check stable registrations without rewriting historical recipe evidence."""
import argparse
import importlib.util
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def require(value, message):
    if not value:
        raise ValueError(message)

def tables(root=ROOT, plugin_source=None):
    historical = read(root / "suite-support/entry_point_playbooks.json")
    legacy = read(root / "suite-support/function_playbooks.json")
    stable = read(root / "suite-support/stable_coverage.json")
    rows = {}
    for entry in historical:
        id = entry["id"]
        require(id not in rows, f"Duplicate historical entry: {id}")
        rows[id] = (entry["feature_id"], entry["inputs"], "Historical input/recipe", f"{stable['version']} observation not asserted")
    for id, entry in stable["entries"].items():
        require(id not in rows, f"Stable supplement duplicates {id}")
        require(entry["title"] and entry["step"] and entry["proof"], f"Incomplete recipe: {id}")
        rows[id] = (entry["title"], entry["fixtures"], entry["proof"], entry["step"])
    require(len(rows) == 127 and len(historical) == 115 and len(stable["entries"]) == 12,
            "Coverage counts changed; review stable scope before updating.")
    for id, seen in stable["observed"].items():
        require(id in rows and seen.strip(), f"Observation without a registered entry: {id}")
        case, inputs, _, gap = rows[id]
        rows[id] = (case, inputs, f"Observed in {stable['version']}: {seen}", gap if id in stable["entries"] else "See the run record")
    require((root / stable["run_record"]).is_file() and stable["version"] in stable["run_record"],
            "Observations need the run record of the same version")
    for id, (_, inputs, _, _) in rows.items():
        require(bool(inputs), f"No fixture or guide: {id}")
        for item in inputs:
            path = (root / item).resolve()
            require(path.is_relative_to(root.resolve()) and path.is_file(), f"Missing or external fixture: {id}: {item}")
    if plugin_source is not None:
        plugin_source = plugin_source.resolve()
        proc = subprocess.run(["git", "-C", str(plugin_source), "rev-parse", "HEAD^{tree}"],
                              text=True, capture_output=True, check=True)
        pin = subprocess.run(["git", "-C", str(plugin_source), "rev-parse", stable["plugin_main"] + "^{tree}"],
                             text=True, capture_output=True, check=True)
        require(proc.stdout.strip() == pin.stdout.strip(), "Source is not the pinned main tree; verify/refresh the stable audit")
        dirty = subprocess.run(["git", "-C", str(plugin_source), "status", "--porcelain", "--untracked-files=no"],
                               text=True, capture_output=True, check=True)
        require(not dirty.stdout.strip(), "Source tracked tree is dirty")
        version = re.search(r"(?m)^pluginVersion\s*=\s*(\S+)", (plugin_source / "gradle.properties").read_text("utf-8"))
        require(version and version[1] == stable["version"], "Source product version changed")
        parser_path = root / "projects/workspace/qa-support/verify_coverage.py"
        spec = importlib.util.spec_from_file_location("demo_registration_parser", parser_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        got = {f"{group}:{entry}" for group, names in module.registered(plugin_source).items() for entry in names}
        require(got == rows.keys(), f"Stable registration drift: missing={sorted(got - rows.keys())!r}; stale={sorted(rows.keys() - got)!r}")
        feature_meta = read(plugin_source / "marketplace/media/feature-coverage.json")
        actual = {entry["id"]: entry["capability"] for entry in feature_meta["features"]}
        require(actual == {entry["id"]: entry["source_capability"] for entry in legacy["features"]},
                "Legacy source capability definitions drifted")
    return stable, rows, legacy["features"]

def markdown(stable, rows, features):
    def safe(value):
        return str(value).replace("|", "\\|").replace("\n", " ")
    def links(paths):
        return ", ".join(f"[{safe(Path(p).name)}](../{p})" for p in paths)
    lines = [f"# Stable {stable['version']} coverage crosswalk", "",
             f"Registrations compared with the release source `{stable['stable_source']}`. Observations: [run record](../{stable['run_record']}).",
             "This covers eight audited registration groups, not every IntelliJ extension or 127 successful product runs. See [acceptance plan](DEMO_PLAN.md).",
             "", "## 127 entry points in eight audited registration groups", "",
             "| Registry entry | Case | Fixture/guide | Current proof | Gap or control |",
             "| --- | --- | --- | --- | --- |"]
    for id, (case, inputs, proof, gap) in sorted(rows.items()):
        lines.append("| " + " | ".join([f"`{safe(id)}`", safe(case), links(inputs), safe(proof), safe(gap)]) + " |")
    lines += ["", "## 62 legacy capability definitions in the current source inventory", "",
              "The capability ID/text list still matches current source. The recipes retain their original proof limits.",
              "", "| Capability | Case | Fixture/guide | Default proof |",
              "| --- | --- | --- | --- |"]
    for entry in features:
        lines.append("| " + " | ".join([f"`{entry['id']}`", safe(entry["title"]), links(entry["inputs"]), "Recipe; consumer run not asserted"]) + " |")
    return "\n".join(lines) + "\n"

def check(plugin_source=None, *, write=False, root=ROOT):
    stable, rows, features = tables(root, plugin_source)
    target = root / "docs/DEMO_COVERAGE.md"
    expected = markdown(stable, rows, features)
    if write:
        target.write_text(expected, encoding="utf-8", newline="\n")
    require(target.read_text(encoding="utf-8") == expected, "Coverage crosswalk stale; regenerate after reviewing inputs")
    return {"status": "STABLE_COVERAGE_INPUTS_PASS", "registered": len(rows), "legacy_capabilities": len(features),
            "source_compared": plugin_source is not None, "consumer_runs": "NOT_ASSERTED"}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--plugin-source", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    print(json.dumps(check(a.plugin_source, write=a.write)))
