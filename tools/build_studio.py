#!/usr/bin/env python3
"""Build a seven-skill Design Studio catalog for local use with Python 3.9+.

Only paths listed in sources.json are read from upstream archives. No upstream
build script, hook, or installer is executed. Review source licenses before
redistributing a build.
"""

import argparse
import hashlib
import json
import re
import shutil
import stat
import tempfile
import urllib.request
import zipfile
from contextlib import contextmanager
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = Path("plugins/design-studio")
CATALOG = Path(".agents/plugins/marketplace.json")
ROLES = {
    "frontend-design": (
        "Review a design direction against the brief for generic AI patterns, hierarchy, "
        "typography, and writing. Use for a second opinion on visual concepts or when "
        "Anthropic Frontend Design is requested."
    ),
    "gemini-frontend-design": (
        "Refine web composition, first screen, visual hierarchy and user-facing UI copy "
        "using Gemini Frontend Design. Use for this stage or a specific Google design request."
    ),
    "frontend-app-builder": (
        "Implement a new web interface from a visual concept or compare the working frontend "
        "with a mockup. Use for code and browser fidelity in Design Studio."
    ),
    "design-taste-frontend": (
        "Explore art direction, references and alternative layouts using Taste Skill. "
        "Use for a fresh visual direction or when a Taste guide is requested."
    ),
    "impeccable": (
        "Use Impeccable for product context, UX critique, accessibility audits, targeted "
        "polish and documentation of an existing design system. Supports specific "
        "Impeccable commands."
    ),
    "ui-ux-pro-max": (
        "Search for palettes, type pairings, interface patterns and stack guidelines using "
        "UI UX Pro Max. Use when selecting or comparing visual systems."
    ),
}


@contextmanager
def archive_for(name, source, archives):
    """Keep at most one downloaded repository on disk. Offline mode never falls back."""
    if archives is not None:
        with zipfile.ZipFile(archives / f"{name}.zip") as archive:
            yield archive
        return

    url = f"https://codeload.github.com/{source['repo']}/zip/{source['commit']}"
    with tempfile.TemporaryFile() as tmp:
        with urllib.request.urlopen(url, timeout=120) as response:
            shutil.copyfileobj(response, tmp, length=1024 * 1024)
        tmp.seek(0)
        with zipfile.ZipFile(tmp) as archive:
            yield archive


def relative_path(path):
    """Accept only simple repository paths, independent of the host platform."""
    if "\\" in path or ":" in path or any(p in ("", ".", "..") for p in path.split("/")):
        raise ValueError(f"Invalid source path: {path!r}")
    return path


def verified_files(archive, source):
    # GitHub wraps snapshots in one directory. Ignore unrelated paths and never
    # use archive-provided file names, permissions or symlinks for extraction.
    roots = {item.filename.partition("/")[0] for item in archive.infolist()}
    if len(roots) != 1:
        raise ValueError("Expected one top-level directory in the archive")
    root = relative_path(roots.pop())
    base = relative_path(source["base"])
    for key, expected in source["files"].items():
        path = relative_path(key.removeprefix("/"))
        member = path if key.startswith("/") else f"{base}/{path}"
        dest = Path(path).name if key.startswith("/") else path
        info = archive.getinfo(f"{root}/{member}")
        if info.is_dir() or stat.S_ISLNK(info.external_attr >> 16):
            raise ValueError(f"Expected a regular file: {member}")
        if info.file_size > 32 * 1024 * 1024:
            raise ValueError(f"Unexpectedly large file: {member}")
        data = archive.read(info)
        # Match the pinned Git object ID before making any local adaptations.
        blob = hashlib.sha1(f"blob {len(data)}\0".encode("ascii"), usedforsecurity=False)
        blob.update(data)
        if blob.hexdigest() != expected:
            raise ValueError(f"Git blob ID mismatch for {source['repo']}/{member}")
        yield dest, data


def render_ui_ux(folder):
    """Expand the pinned UI UX Pro Max templates for the Codex layout."""
    templates = folder / "templates"
    config = json.loads((templates / "platforms/codex.json").read_text(encoding="utf-8"))
    body = (templates / "base/skill-content.md").read_text(encoding="utf-8")
    quick = (templates / "base/quick-reference.md").read_text(encoding="utf-8")
    body = re.sub(r"{{#NOQR}}.*?{{/NOQR}}", "", body, flags=re.DOTALL)
    body = body.replace("{{#QR}}", "").replace("{{/QR}}", "")
    body = body.replace("{{TITLE}}", config["title"]).replace("{{DESCRIPTION}}", config["description"])
    body = body.replace("{{QUICK_REFERENCE}}", "\n" + quick)
    body = body.replace("{{SCRIPT_PATH}}", '"<skill-base-dir>/scripts/search.py"')
    body = body.replace(
        "The commands below use the install-rooted path so they resolve when run from the project root.",
        "Replace <skill-base-dir> with the absolute folder containing this SKILL.md, "
        "including when invoked from a plugin.",
    )
    if "{{" in body:
        raise ValueError("Unresolved UI UX Pro Max template placeholder")
    return body


def adapt_skill(name, folder):
    path = folder / "SKILL.md"
    notice = (
        "<!-- Design Studio local adaptation. Scoped discovery and stage routing. "
        "Upstream source in ../../sources.json. -->"
    )
    if name == "ui-ux-pro-max":
        extra = ""
        body = render_ui_ux(folder)
    else:
        text = path.read_text(encoding="utf-8")
        header, sep, body = text.partition("\n---\n")
        if not sep or not header.startswith(f"---\nname: {name}\ndescription:"):
            raise ValueError(f"Unexpected front matter in {name}")
        # Keep upstream license and version metadata. Taste uses a multiline
        # description followed by a Stop hook, both omitted from the portable kit.
        extra = header.split("\n", 3)[3] + "\n" if header.count("\n") >= 3 else ""
        if name == "design-taste-frontend":
            extra = ""
            body = re.sub(r" For an existing 2\.5 kit build .*?\(references/kit\.md\) instead\.", "", body)
            if "references/kit.md" in body:
                raise ValueError("Unexpected legacy Taste kit reference")
            notice += "\n<!-- Portable 2.6 selection per upstream pack.mjs. Legacy kit and stop hook omitted. -->"
    result = (
        f"---\nname: {name}\ndescription: {json.dumps(ROLES[name])}\n{extra}---\n\n"
        f"{notice}\n\n"
        "For a multi-stage design task, use the scope and priority rules in "
        "[design-ui](../design-ui/SKILL.md) once. When called from there, apply only "
        "the requested stage below. Keep a focused task focused.\n"
        + body
    )
    path.write_bytes(result.encode("utf-8"))
    if name == "impeccable":
        (folder / "scripts/impeccable").chmod(0o755)


def assemble(stage, archives):
    sources = json.loads((ROOT / "tools/sources.json").read_text(encoding="utf-8"))
    if set(sources) != set(ROLES):
        raise ValueError("Expected exactly the six Design Studio companion skills")
    plugin = stage / PLUGIN
    (stage / CATALOG).parent.mkdir(parents=True)
    shutil.copyfile(ROOT / CATALOG, stage / CATALOG)
    shutil.copytree(
        ROOT / PLUGIN / "skills/design-ui", plugin / "skills/design-ui",
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"),
    )
    shutil.copyfile(ROOT / PLUGIN / "plugin.json", plugin / "plugin.json")
    provenance = []
    for name, source in sources.items():
        repo, commit = source["repo"], source["commit"]
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo) or not re.fullmatch(r"[a-f0-9]{40}", commit):
            raise ValueError(f"Expected a repository and pinned commit for {name}")
        print(f"Verifying {name} ({repo} @ {commit[:12]})", flush=True)
        folder = plugin / "skills" / name
        with archive_for(name, source, archives) as archive:
            for dest, data in verified_files(archive, source):
                target = folder / dest
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as file:
                    file.write(data)
        adapt_skill(name, folder)
        provenance.append({
            "name": name,
            "source": f"https://github.com/{repo}/tree/{commit}/{source['base']}",
            "revision": commit,
        })
    (plugin / "sources.json").write_bytes((json.dumps(provenance, indent=2) + "\n").encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives", type=Path, metavar="DIR",
                        help="Use local <skill-name>.zip files only, without network access")
    parser.add_argument("--output", type=Path, default=ROOT / "dist/design-studio",
                        help="New output directory (default: dist/design-studio)")
    args = parser.parse_args()
    output = args.output.expanduser()
    if output.exists() or output.is_symlink():
        parser.error(f"Output already exists: {output}")
    try:
        with tempfile.TemporaryDirectory(prefix="design-studio-") as tmp:
            stage = Path(tmp)
            assemble(stage, args.archives)
            # copytree creates the output exclusively, even if another build
            # finished while this process was fetching the source archives.
            shutil.copytree(stage, output)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as error:
        parser.exit(1, f"Build failed: {error}\n")
    print(f"Built Design Studio with seven skills in {output}")


if __name__ == "__main__":
    main()
