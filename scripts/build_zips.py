#!/usr/bin/env python3
"""build_zips.py — package each skill as dist/<name>.zip for upload surfaces
(claude.ai Customize → Skills, ChatGPT Skills → Upload).

Each archive's ROOT is the skill folder (<name>/SKILL.md). For upload safety:
  - every file is stored 0644 and every folder 0755 (ChatGPT can reject
    skills whose files are 0600),
  - text files are written with LF line endings,
  - __pycache__, *.pyc and .DS_Store are skipped,
  - when the frontmatter description is longer than the claude.ai upload
    limit (200 chars), the zip's SKILL.md uses `metadata.short-description`
    instead; with no short description the skill is still zipped and a
    warning is printed (the plugin / install.sh channels are unaffected).

Usage: build_zips.py [--repo DIR] [--out DIR] [--only NAME ...]
Exit: 0 ok (warnings allowed) · 1 a skill could not be packaged · 2 usage/IO.
"""
import argparse
import json
import os
import re
import sys
import zipfile

LIMIT = 200
TEXT = {".md", ".txt", ".py", ".sh", ".json", ".yaml", ".yml", ".csv", ".toml", ".mjs", ".js"}
SKIP_DIRS = {"__pycache__", ".git"}
SKIP_FILES = {".DS_Store"}


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return (m.group(1), m.end()) if m else (None, 0)


def description_of(fm):
    m = re.search(r"^description:\s*>-?\s*\n((?:[ ]{2,}.*\n?)+)", fm, re.M)
    if m:
        return " ".join(m.group(1).split()), m.span()
    m = re.search(r"^description:\s*(.+)$", fm, re.M)
    return (m.group(1).strip().strip('"'), m.span()) if m else (None, None)


def short_of(fm):
    m = re.search(r"^\s+short-description:\s*(.+)$", fm, re.M)
    if not m:
        return None
    raw = m.group(1).strip()
    if raw.startswith('"'):
        try:
            return json.loads(raw)
        except ValueError:
            pass
    return raw.strip('"').strip("'")


def upload_skill_md(text, name, warnings):
    text = text.replace("\r\n", "\n")
    fm, end = frontmatter(text)
    if fm is None:
        raise ValueError("no YAML frontmatter")
    desc, span = description_of(fm)
    if not desc:
        raise ValueError("no description")
    if len(desc) <= LIMIT:
        return text
    short = short_of(fm)
    if not short:
        warnings.append(f"{name}: description is {len(desc)} chars (> {LIMIT}) and has no metadata.short-description — claude.ai upload will reject it")
        return text
    if len(short) > LIMIT:
        raise ValueError(f"short-description is {len(short)} chars (> {LIMIT})")
    quoted = json.dumps(short.replace("\n", " "), ensure_ascii=False)  # valid YAML double-quoted scalar
    new_fm = fm[:span[0]] + "description: " + quoted + ("\n" if fm[span[1]-1:span[1]] == "\n" else "") + fm[span[1]:]
    return "---\n" + new_fm.rstrip("\n") + "\n---\n" + text[end:]


def build(skill_dir, out_dir, warnings):
    name = os.path.basename(skill_dir.rstrip("/\\"))
    target = os.path.join(out_dir, name + ".zip")
    tmp = target + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        dirinfo = zipfile.ZipInfo(name + "/")
        dirinfo.external_attr = (0o40755 << 16) | 0x10
        z.writestr(dirinfo, b"")
        for root, dirs, files in os.walk(skill_dir):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
            rel_root = os.path.relpath(root, skill_dir)
            if rel_root != ".":
                di = zipfile.ZipInfo(f"{name}/{rel_root.replace(os.sep, '/')}/")
                di.external_attr = (0o40755 << 16) | 0x10
                z.writestr(di, b"")
            for f in sorted(files):
                if f in SKIP_FILES or f.endswith(".pyc"):
                    continue
                path = os.path.join(root, f)
                arc = f"{name}/{os.path.relpath(path, skill_dir).replace(os.sep, '/')}"
                data = open(path, "rb").read()
                if os.path.splitext(f)[1].lower() in TEXT:
                    t = data.decode("utf-8").replace("\r\n", "\n")
                    if arc == f"{name}/SKILL.md":
                        t = upload_skill_md(t, name, warnings)
                    data = t.encode("utf-8")
                info = zipfile.ZipInfo(arc, date_time=(2026, 1, 1, 0, 0, 0))
                info.external_attr = (0o100644 << 16)
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, data)
    # overwrite in place (works where unlink is blocked)
    with open(tmp, "rb") as src, open(target, "wb") as dst:
        dst.write(src.read())
    try:
        os.remove(tmp)
    except OSError:
        pass
    return target


def main():
    ap = argparse.ArgumentParser()
    here = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("--repo", default=os.path.dirname(here))
    ap.add_argument("--out")
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    skills = os.path.join(a.repo, "skills")
    out = a.out or os.path.join(a.repo, "dist")
    if not os.path.isdir(skills):
        print(f"[build-zips] ERROR: no skills/ in {a.repo}", file=sys.stderr)
        return 2
    os.makedirs(out, exist_ok=True)
    warnings, failed, count = [], 0, 0
    for d in sorted(os.listdir(skills)):
        sd = os.path.join(skills, d)
        if not os.path.isfile(os.path.join(sd, "SKILL.md")):
            continue
        if a.only and d not in a.only:
            continue
        try:
            print(f"built {os.path.relpath(build(sd, out, warnings), a.repo)}")
            count += 1
        except (ValueError, OSError, UnicodeDecodeError) as e:
            print(f"[build-zips] FAIL {d}: {e}", file=sys.stderr)
            failed += 1
    for w in warnings:
        print(f"[build-zips] WARN {w}")
    print(f"Done. {count} skill zip(s) in {os.path.relpath(out, a.repo)}/ · {len(warnings)} warning(s) · {failed} failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
