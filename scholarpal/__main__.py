"""Paper preparation, agent handoff and portable study guides."""
import argparse
import json
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

ROOT = Path(__file__).parent
AGENTS = {"codex": ["codex", "exec", "--skip-git-repo-check"],
          "antigravity": ["agy", "-p"],
          "claude": ["claude", "-p"], "opencode": ["opencode", "run"],
          "pi": ["pi", "-p"], "omp": ["omp", "-p"]}
TASK = ("Read brief.md, example.json and source.txt in the current directory. "
        "Follow brief.md. Return the complete guide JSON on stdout without commentary. "
        "Do not modify files.")


def read(path):
    return path.read_text(encoding="utf8")


def write(path, value):
    path.write_text(value, encoding="utf8")


def extract(source):
    if source.startswith("arxiv:"):
        ident = source[6:]
        if not re.fullmatch(r"[0-9]{4}\.[0-9]{4,5}(v[0-9]+)?", ident):
            raise ValueError("Use arxiv:1706.03762 or a local PDF")
        with urlopen("https://arxiv.org/pdf/" + ident, timeout=45) as response:
            data = response.read(64 * 1024 * 1024 + 1)
        if len(data) > 64 * 1024 * 1024 or not data.startswith(b"%PDF"):
            raise ValueError("Expected an arXiv PDF of at most 64 MiB")
    elif Path(source).suffix.lower() == ".pdf":
        data = Path(source).read_bytes()
    else:
        return read(Path(source))
    if not shutil.which("pdftotext"):
        raise ValueError("Install Poppler (pdftotext) for PDF input")
    return subprocess.run(["pdftotext", "-enc", "UTF-8", "-", "-"], input=data,
                          stdout=subprocess.PIPE, check=True, timeout=90).stdout.decode()


def prepare(source, folder, focus):
    raw = extract(source)
    if not raw.strip():
        raise ValueError("No text extracted. OCR the document first.")
    pages = raw.rstrip("\f").split("\f")
    folder.mkdir(parents=True, exist_ok=False)
    write(folder / "pages.json", json.dumps(pages, ensure_ascii=False))
    write(folder / "source.txt", "\n".join(
        f"--- Page {i} ---\n{p}" for i, p in enumerate(pages, 1)))
    write(folder / "brief.md", read(ROOT / "brief.md") + "\nReader focus: " + focus)
    shutil.copy(ROOT / "example.json", folder)


def validate(guide, count):
    def require(obj, key, kind=str):
        if not isinstance(obj, dict) or type(obj.get(key)) is not kind:
            raise ValueError(f"Expected {kind.__name__} for {key}")
        if kind is str and not obj[key].strip() and key != "url":
            raise ValueError(f"Empty {key}")
        return obj[key]

    for key, shape in json.loads(read(ROOT / "example.json")).items():
        if isinstance(shape, str):
            require(guide, key)
            continue
        entries = require(guide, key, list)
        if not entries and key not in ("math", "lineage"):
            raise ValueError(f"Missing entries in {key}")
        for entry in entries:
            for name, sample in shape[0].items():
                value = require(entry, name, type(sample))
                if name == "page" and not 1 <= value <= count:
                    raise ValueError(f"Invalid {key} page {value}")
                if name == "steps" and (not value or any(
                        not isinstance(s, str) or not s.strip() for s in value)):
                    raise ValueError("Provide derivation steps as strings")
                if name == "url" and value:
                    link = urlsplit(value)
                    if link.scheme != "https" or not link.hostname:
                        raise ValueError("Use HTTPS references or an empty string")


def write_reader(folder, guide, pages, pdf=""):
    payload = json.dumps([guide, pages, pdf]).replace("<", "\\u003c")
    write(folder / "index.html", read(ROOT / "reader.html").replace("__DATA__", payload))


def publish(folder, site, pdf):
    """Export only visible fields. Never copy source pages or the agent response."""
    if folder is None:
        guide = json.loads(read(ROOT / "attention.json"))
        count = 15
        pdf = "https://arxiv.org/pdf/1706.03762"
    else:
        if site.resolve() == folder.resolve():
            raise ValueError("Choose a public directory separate from the study")
        guide = json.loads(read(folder / "guide.json"))
        count = len(json.loads(read(folder / "pages.json")))
    validate(guide, count)
    if pdf:
        link = urlsplit(pdf)
        if link.scheme != "https" or not link.hostname or link.username or link.password:
            raise ValueError("Provide a public HTTPS PDF URL")
    schema = json.loads(read(ROOT / "example.json"))
    public = {}
    for key, shape in schema.items():
        if isinstance(shape, list):
            public[key] = [{k: entry[k] for k in shape[0]} for entry in guide[key]]
        else:
            public[key] = guide[key]
    site.mkdir(parents=True, exist_ok=True)
    write_reader(site, public, [None] * count, pdf)
    (site / ".nojekyll").touch()
    print(f"Review {site / 'index.html'} before committing it to your fork.")


def render(folder, audio=False):
    pages = json.loads(read(folder / "pages.json"))
    guide = json.loads(read(folder / "guide.json"))
    validate(guide, len(pages))
    write_reader(folder, guide, pages)
    script = "\n\n".join(f"Chapter {i}. {c['title']}.\n\n{c['body']}"
                         for i, c in enumerate(guide["chapters"], 1))
    write(folder / "lecture.txt", script)
    if audio:
        engine = shutil.which("espeak-ng") or shutil.which("espeak")
        if not engine:
            raise ValueError("Guide built. Install espeak-ng for WAV export.")
        subprocess.run([engine, "-f", "lecture.txt", "-w", "lecture.wav"],
                       cwd=folder, check=True)
    print((folder / "index.html").resolve())


def generate(folder, command):
    result = subprocess.run([*command, TASK], cwd=folder, stdout=subprocess.PIPE,
                            encoding="utf8", check=True, timeout=3600)
    answer = result.stdout.strip()
    if answer.startswith("```") and answer.endswith("```"):
        answer = answer.split("\n", 1)[-1][:-3]
    write(folder / "response.txt", answer)
    guide = json.loads(answer)
    validate(guide, len(json.loads(read(folder / "pages.json"))))
    write(folder / "guide.json", json.dumps(guide, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(prog="scholar-pal")
    actions = parser.add_subparsers(dest="action", required=True)
    pages = actions.add_parser("pages", help="Export a public dashboard for GitHub Pages")
    pages.add_argument("folder", nargs="?", type=Path, help="Study folder (default: Transformer example)")
    pages.add_argument("--site", type=Path, default=Path("docs"))
    pages.add_argument("--pdf", default="", help="Public PDF URL for source page links")
    for name in ("demo", "prepare", "run", "build"):
        sub = actions.add_parser(name)
        if name in ("prepare", "run"):
            sub.add_argument("source")
            sub.add_argument("--focus", default="Graduate level, full paper")
        sub.add_argument("folder", type=Path)
        if name != "prepare":
            sub.add_argument("--wav", action="store_true")
        if name == "run":
            group = sub.add_mutually_exclusive_group(required=True)
            group.add_argument("--agent", choices=AGENTS)
            group.add_argument("--command", help="Executable and flags, prompt appended")
    args = parser.parse_args()
    folder = args.folder
    try:
        if args.action == "pages":
            return publish(folder, args.site, args.pdf)
        if args.action == "demo":
            prepare(str(ROOT / "sample.md"), folder, "")
            shutil.copy(ROOT / "example.json", folder / "guide.json")
        elif args.action in ("prepare", "run"):
            prepare(args.source, folder, args.focus)
            if args.action == "prepare":
                print(f"Follow {folder}/brief.md using source.txt and example.json "
                      f"in that directory. Save {folder}/guide.json then run "
                      f"scholar-pal build {shlex.quote(str(folder))}")
                return
            command = AGENTS[args.agent] if args.agent else shlex.split(args.command)
            if not command:
                raise ValueError("Empty agent command")
            generate(folder, command)
        render(folder, args.wav)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        sys.exit(f"scholar-pal: {exc}")


if __name__ == "__main__":
    main()
