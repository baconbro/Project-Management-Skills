#!/usr/bin/env python3
"""Build the upload files for Claude.ai, Claude Desktop and Cowork. Standard library only.

Writes into dist/ (or the directory given with --out):

  project-management-skills-plugin.zip
      The whole plugin in the standard plugin layout that every surface documents:
      .claude-plugin/plugin.json, skills/<name>/SKILL.md, agents/<name>.md, LICENSE,
      README.md.
      Use it with Customize > Plugins > Add > Upload plugin, or `claude --plugin-dir`.
      (The repository keeps the skills under .claude/skills/ and points the manifest at
      them; the ZIP moves them to skills/ and drops that pointer, so it does not depend on
      a surface honouring a custom skills path.)

  skills/<name>.zip
      One ZIP per skill, holding the skill folder itself (risk-register/SKILL.md ...).
      Use it with Customize > Skills > + > Create skill > Upload a skill.

Usage:
    python tools/build_zips.py            # build into dist/
    python tools/build_zips.py --out DIR  # build somewhere else
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, ".claude", "skills")
AGENTS = os.path.join(ROOT, "agents")
MANIFEST = os.path.join(ROOT, ".claude-plugin", "plugin.json")
SKIP_DIRS = {"__pycache__"}
SKIP_FILES = {".DS_Store", "Thumbs.db", "desktop.ini"}
FIXED_TIME = (2026, 1, 1, 0, 0, 0)  # reproducible archives: same input, same bytes


def skill_files(skill_dir):
    """Yield (absolute path, path relative to the skill folder) for every shippable file."""
    for dirpath, dirnames, filenames in os.walk(skill_dir):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith("."))
        for fname in sorted(filenames):
            if fname in SKIP_FILES or fname.endswith((".pyc", ".pyo")):
                continue
            full = os.path.join(dirpath, fname)
            yield full, os.path.relpath(full, skill_dir).replace(os.sep, "/")


def add(zf, arcname, data=None, path=None):
    info = zipfile.ZipInfo(arcname, date_time=FIXED_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    if data is None:
        with open(path, "rb") as fh:
            data = fh.read()
    zf.writestr(info, data)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build the plugin ZIP and one ZIP per skill.")
    parser.add_argument("--out", default=os.path.join(ROOT, "dist"), help="output directory (default: dist/)")
    args = parser.parse_args(argv)

    try:
        with open(MANIFEST, encoding="utf-8") as fh:
            manifest = json.load(fh)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {MANIFEST}: {exc}", file=sys.stderr)
        return 2
    skills = sorted(d for d in os.listdir(SKILLS) if os.path.isfile(os.path.join(SKILLS, d, "SKILL.md")))
    if not skills:
        print(f"error: no skills found under {SKILLS}", file=sys.stderr)
        return 2

    out = os.path.abspath(args.out)
    os.makedirs(os.path.join(out, "skills"), exist_ok=True)

    # 1. the plugin, in the standard layout (skills/ at the plugin root, default scan)
    manifest.pop("skills", None)
    plugin_zip = os.path.join(out, f"{manifest['name']}-plugin.zip")
    count = 0
    with zipfile.ZipFile(plugin_zip, "w") as zf:
        add(zf, ".claude-plugin/plugin.json", data=(json.dumps(manifest, indent=2) + "\n").encode("utf-8"))
        icon = manifest.get("icon")
        if icon:
            icon_path = os.path.normpath(os.path.join(ROOT, icon))
            if os.path.isfile(icon_path):
                add(zf, os.path.relpath(icon_path, ROOT).replace(os.sep, "/"), path=icon_path)
        for name in ("LICENSE", "README.md"):
            if os.path.isfile(os.path.join(ROOT, name)):
                add(zf, name, path=os.path.join(ROOT, name))
        for skill in skills:
            for full, rel in skill_files(os.path.join(SKILLS, skill)):
                add(zf, f"skills/{skill}/{rel}", path=full)
                count += 1
        agents = []
        if os.path.isdir(AGENTS):
            for full, rel in skill_files(AGENTS):
                if rel.endswith(".md"):
                    add(zf, f"agents/{rel}", path=full)
                    agents.append(rel)
    print(f"{os.path.relpath(plugin_zip, ROOT)}: {len(skills)} skills, {count} skill files, "
          f"{len(agents)} agent(s), {os.path.getsize(plugin_zip) // 1024} KiB")

    # 2. one ZIP per skill, holding the skill folder itself
    for skill in skills:
        path = os.path.join(out, "skills", f"{skill}.zip")
        with zipfile.ZipFile(path, "w") as zf:
            for full, rel in skill_files(os.path.join(SKILLS, skill)):
                add(zf, f"{skill}/{rel}", path=full)
    print(f"{os.path.relpath(os.path.join(out, 'skills'), ROOT)}/: {len(skills)} skill ZIPs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
