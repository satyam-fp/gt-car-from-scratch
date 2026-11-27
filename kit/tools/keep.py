#!/usr/bin/env python3
"""Keeps an asset, and how it came to be, in a library outside the repository.

    python3 tools/keep.py <kind>/<name> --game racing \\
        --files app/assets/cars/gt.glb app/assets/cars/gt_livery.png \\
        --made-by tools/gtcar.py tools/livery.py \\
        --command "blender --background --python tools/gtcar.py -- --out ..." \\
        --brief target/gtcar/brief.md \\
        --pictures target/gtcar/g/beside-front34_blue.jpg \\
        --note "second pass: lamps behind lenses, cut vents; the first judge's list"
    python3 tools/keep.py --list

A game's assets are not in git: they are fetched or made by scripts into
folders git ignores, in worktrees that are removed. Anything made, fetched
or generated for a game (a model, a picture, a sound, a film, a scan made
light) is worth more than the game it was made for, and so is the way
from nothing to it. Call this each time an asset is made or made again,
at the time, not at the end: every call adds a version, and the versions
that were thrown away are part of the way.

What is kept, under `<library>/<kind>/<name>/v<N>/`:

- `files/`     the asset itself (`--files`: files or whole folders)
- `scripts/`   a copy of every script that made it, as it was (`--made-by`),
               with the repository's commit beside it
- `brief.md`   what was asked for (`--brief`: a file holding the description
               given to a service, or the prompt given to the agent that
               made it, or what you set out to make and why, in your words)
- `pictures/`  what it looks like, and the judge's pictures if any
- and in `HOW.md` beside the versions: the command, where it came from and
  its licence (`--source`, `--licence`), the note, the date and the game.

It refuses an asset with neither `--made-by` nor `--source` (say how it
was made or where it came from), and a `--source` with no `--licence`.

`<kind>` is one of a short list you may add to: car, track, tree, plant,
prop, building, person, sky, ground, sound, music, sprite, tileset, film,
reference. The library is `~/…/tachyon-assets` beside the repository's
main checkout unless `TACHYON_ASSETS` names another folder; `INDEX.md` at
its top lists everything in it.
"""
import argparse, datetime, hashlib, json, os, pathlib, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent.parent


def library():
    named = os.environ.get("TACHYON_ASSETS")
    if named:
        return pathlib.Path(named).expanduser()
    # In a worktree the common git folder is the main checkout's; the
    # library sits beside that checkout so that removing a worktree, or
    # the repository, does not remove it.
    try:
        common = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                                capture_output=True, text=True, check=True).stdout.strip()
        main = pathlib.Path(common).parent
    except Exception:
        main = HERE
    return main.parent / "tachyon-assets"


def commit():
    try:
        told = subprocess.run(["git", "-C", str(HERE), "log", "-1", "--format=%h %cI"], capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(HERE), "status", "--short"], capture_output=True, text=True).stdout.strip()
        return told + (" (with uncommitted changes)" if dirty else "")
    except Exception:
        return "unknown"


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def bring(sources, into, known):
    """Copy files and folders into a folder; a file already in the library whole is linked, not copied again."""
    kept = []
    for source in sources:
        source = pathlib.Path(source).expanduser()
        if not source.exists():
            raise SystemExit(f"{source} does not exist")
        each = [source] if source.is_file() else sorted(p for p in source.rglob("*") if p.is_file())
        base = source.parent
        for file in each:
            to = into / file.relative_to(base)
            # Two files of one name from different folders must both be kept:
            # the second takes its folder's name in front.
            if to.exists() and source.is_file():
                to = into / f"{file.parent.name}-{file.name}"
                n = 2
                while to.exists():
                    to = into / f"{file.parent.name}-{n}-{file.name}"
                    n += 1
            to.parent.mkdir(parents=True, exist_ok=True)
            mark = digest(file)
            if mark in known and pathlib.Path(known[mark]).exists():
                try:
                    os.link(known[mark], to)
                except OSError:
                    shutil.copy2(file, to)
            else:
                shutil.copy2(file, to)
                known[mark] = str(to)
            kept.append({"file": str(to.relative_to(into)), "bytes": file.stat().st_size, "sha256": mark})
    return kept


def how(asset, record):
    said = [f"# {record['name']}", "",
            "How this asset came to be, newest version last. Each version's folder holds the asset (`files/`),",
            "the scripts that made it as they were (`scripts/`), what was asked for (`brief.md`) and pictures.", ""]
    for v in record["versions"]:
        said += [f"## v{v['n']}  ({v['date']}, for {v['game']})", ""]
        if v.get("note"):
            said += [v["note"], ""]
        if v.get("source"):
            said += [f"- From: {v['source']}", f"- Licence: {v['licence']}"]
        if v.get("made_by"):
            said += [f"- Made by: {', '.join('`' + s + '`' for s in v['made_by'])} (repository at {v['commit']})"]
        if v.get("command"):
            said += [f"- Run as: `{v['command']}`"]
        if v.get("brief"):
            said += [f"- What was asked for: `v{v['n']}/brief.md`"]
        said += [f"- Files: {len(v['files'])}, {sum(f['bytes'] for f in v['files']):,} bytes"]
        said += [f"  - `{f['file']}` ({f['bytes']:,})" for f in v["files"][:40]]
        if len(v["files"]) > 40:
            said += [f"  - and {len(v['files']) - 40} more (asset.json lists all)"]
        said += [""]
    (asset / "HOW.md").write_text("\n".join(said))


def index(root):
    rows = []
    for file in sorted(root.glob("*/*/asset.json")):
        record = json.loads(file.read_text())
        last = record["versions"][-1]
        origin = last.get("source") or ", ".join(pathlib.Path(s).name for s in last.get("made_by", []))
        rows.append(f"| `{record['name']}` | {last['game']} | {len(record['versions'])} | {last['date']} | "
                    f"{sum(f['bytes'] for f in last['files']) / 1e6:.1f} MB | {last.get('licence') or 'made here'} | {origin[:90]} |")
    head = ["# The asset library", "",
            "Everything made, fetched or generated for a game in the Tachyon repository, with how it came to be.",
            "`tools/keep.py` in the repository adds to it (its top says how); each asset's `HOW.md` tells its story.",
            "`prompts/` holds what agents were asked (`tools/prompts.py`).", "",
            "| asset | game | versions | last kept | size | licence | from |", "| --- | --- | --- | --- | --- | --- | --- |"]
    (root / "INDEX.md").write_text("\n".join(head + rows) + "\n")
    return len(rows)


def main():
    root = library()
    if "--list" in sys.argv:
        root.mkdir(parents=True, exist_ok=True)
        count = index(root)
        print(f"{root}: {count} assets (INDEX.md)")
        print((root / "INDEX.md").read_text())
        return
    parser = argparse.ArgumentParser(description="Keep an asset and how it came to be (see the top of this file).")
    parser.add_argument("name", help="<kind>/<name>, as car/gt-prototype")
    parser.add_argument("--game", required=True)
    parser.add_argument("--files", nargs="+", required=True)
    parser.add_argument("--made-by", nargs="*", default=[])
    parser.add_argument("--command", default="")
    parser.add_argument("--source", default="")
    parser.add_argument("--licence", default="")
    parser.add_argument("--brief", default="")
    parser.add_argument("--pictures", nargs="*", default=[])
    parser.add_argument("--note", default="")
    args = parser.parse_args()
    if args.name.count("/") != 1:
        raise SystemExit("name the asset <kind>/<name>, as car/gt-prototype")
    if not args.made_by and not args.source:
        raise SystemExit("say how it was made (--made-by <scripts>) or where it came from (--source <address> --licence <licence>)")
    if args.source and not args.licence:
        raise SystemExit("an asset from elsewhere needs its licence (--licence CC0, CC-BY 4.0 by <whom>, ...)")

    asset = root / args.name
    asset.mkdir(parents=True, exist_ok=True)
    file = asset / "asset.json"
    record = json.loads(file.read_text()) if file.exists() else {"name": args.name, "versions": []}
    known = {f["sha256"]: str(asset / f"v{v['n']}" / "files" / f["file"]) for v in record["versions"] for f in v["files"]}
    n = len(record["versions"]) + 1
    version = asset / f"v{n}"
    if version.exists():
        shutil.rmtree(version)
    files = bring(args.files, version / "files", known)
    if not files:
        raise SystemExit("no files were given to keep")
    if args.made_by:
        bring(args.made_by, version / "scripts", {})
        (version / "scripts" / "COMMIT.txt").write_text(f"{commit()}\n{HERE}\n")
    if args.pictures:
        bring(args.pictures, version / "pictures", {})
    if args.brief:
        brief = pathlib.Path(args.brief).expanduser()
        if not brief.exists():
            raise SystemExit(f"{brief} does not exist (the brief is a file: what was asked for, word for word)")
        shutil.copy2(brief, version / "brief.md")
    record["versions"].append({
        "n": n, "date": datetime.date.today().isoformat(), "game": args.game, "commit": commit(),
        "made_by": [str(s) for s in args.made_by], "command": args.command, "source": args.source,
        "licence": args.licence, "brief": bool(args.brief), "note": args.note, "files": files})
    file.write_text(json.dumps(record, indent=1))
    how(asset, record)
    count = index(root)
    size = sum(f["bytes"] for f in files)
    print(f"kept {args.name} v{n}: {len(files)} files, {size / 1e6:.1f} MB, in {version}")
    if not args.brief:
        print("  no brief given: what was asked for is not kept (--brief <file>)")
    if not args.pictures:
        print("  no pictures given: nobody can see what it is without opening it (--pictures <files>)")
    print(f"  the library has {count} assets ({root / 'INDEX.md'})")


if __name__ == "__main__":
    main()
