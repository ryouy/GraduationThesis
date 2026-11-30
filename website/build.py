"""Build a static research viewer without editing research files."""
from pathlib import Path
import json
import re
import shutil
import subprocess
import zipfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "_site"
LOCAL = set("md csv png jpg jpeg gif webp svg pdf py json jsonl txt log tsv ipynb".split())
ALLOWED = LOCAL | set("ipynb zip npz npy parquet xlsx pptx docx".split())
MAX_LOCAL = 25 * 1024 * 1024

# Search readable content, not notebook outputs or binary arrays.
TEXT_TYPES = set("md csv tsv py json jsonl txt log svg ipynb pdf docx pptx xlsx".split())
MAX_SEARCH = 25 * 1024 * 1024

def extract_text(src, suffix):
    if suffix == "ipynb":
        data = json.loads(src.read_text(encoding="utf-8-sig"))
        return "\n".join("".join(c.get("source", [])) for c in data.get("cells", []))
    if suffix == "pdf":
        proc = subprocess.run(["pdftotext", "-layout", str(src), "-"], capture_output=True, timeout=45, check=True)
        return proc.stdout.decode("utf-8", errors="replace")
    if suffix in {"docx", "pptx", "xlsx"}:
        with zipfile.ZipFile(src) as z:
            names = [n for n in z.namelist() if (
                suffix == "docx" and n == "word/document.xml"
                or suffix == "pptx" and re.fullmatch(r"ppt/slides/slide\d+\.xml", n)
                or suffix == "xlsx" and (n == "xl/sharedStrings.xml" or re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n))
            )]
            if sum(z.getinfo(n).file_size for n in names) > MAX_SEARCH:
                raise ValueError("expanded document exceeds search limit")
            parts = []
            for n in sorted(names):
                root = ET.fromstring(z.read(n))
                parts.extend(e.text for e in root.iter() if e.tag.rsplit("}", 1)[-1] in {"t", "v"} and e.text)
            return "\n".join(parts)
    return src.read_text(encoding="utf-8-sig", errors="replace")

def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    # Inline the first-party assets as one HTML response. This avoids a stale
    # stylesheet or script being paired with new markup by browser/CDN caches.
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    css = (ROOT / "website/style.css").read_text(encoding="utf-8")
    js = (ROOT / "website/app.js").read_text(encoding="utf-8")
    css_tag = '<link rel="stylesheet" href="website/style.css">'
    js_tag = '<script defer src="website/app.js"></script>'
    assert html.count(css_tag) == 1 and html.count(js_tag) == 1
    assert "</style" not in css.lower() and "</script" not in js.lower()
    html = html.replace(css_tag, "<style>\n" + css + "\n</style>")
    html = html.replace(js_tag, "<script>\ndocument.addEventListener('DOMContentLoaded', () => {\n" + js + "\n});\n</script>")
    (OUT / "index.html").write_text(html, encoding="utf-8")
    # Keep these paths working for older HTML still in browser caches.
    for name in ("website/style.css", "website/app.js"):
        dst = OUT / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, dst)
    (OUT / ".nojekyll").touch()
    # 本実験ダッシュボードは保存済みrun manifestから生成。閲覧時のAPI呼出し不要。
    import sys
    sys.path.insert(0, str(ROOT))
    # 共通基盤のオフライン単体試験をPagesビルドで実行。
    subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "main_experiment/tests", "-v"], cwd=ROOT, check=True)
    # 旧URLはトップREADMEの進捗欄に転送する（別画面を公開しない）。
    (OUT / "dashboard").mkdir()
    (OUT / "dashboard/index.html").write_text(
        '<!doctype html><html lang="ja"><meta charset="utf-8"><meta http-equiv="refresh" '
        'content="0;url=../?file=README.md#本実験の進捗"><title>本実験の進捗</title>'
        '<a href="../?file=README.md#本実験の進捗">READMEの進捗欄を開く</a></html>', encoding="utf-8")
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip()
    files = []
    search_entries = []
    search_skipped = []
    for name in sorted(filter(None, tracked)):
        rel = Path(name)
        if any(part.startswith(".") for part in rel.parts) or rel.parts[0] == "website":
            continue
        suffix = rel.suffix.lower().lstrip(".")
        src = ROOT / rel
        if suffix not in ALLOWED or not src.is_file() or src.is_symlink():
            continue
        size = src.stat().st_size
        local = suffix in LOCAL and size <= MAX_LOCAL
        if local:
            dst = OUT / "data" / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            if suffix == "md":
                # GitHub-only content is not included in the published document.
                md = src.read_text(encoding="utf-8")
                md = re.sub(r"<!--\s*github-only:start\s*-->[\s\S]*?<!--\s*github-only:end\s*-->", "", md)
                if name == "README.md":
                    md = re.sub(r"^\s*\[Web ver\.\]\(https://ryouy\.github\.io/GraduationThesis/?\)[ \t]*(?:\r?\n|$)", "", md, flags=re.I | re.M)
                dst.write_text(md, encoding="utf-8")
            else:
                shutil.copyfile(src, dst)
        files.append({"path": name, "size": size, "local": local})
        if suffix in TEXT_TYPES:
            if size > MAX_SEARCH:
                search_skipped.append(name)
                continue
            try:
                searchable = OUT / "data" / rel if local and suffix == "md" else src
                body = extract_text(searchable, suffix)
                if body.strip():
                    search_entries.append({"path": name, "text": body})
                else:
                    search_skipped.append(name)
            except (OSError, ValueError, TypeError, subprocess.SubprocessError, zipfile.BadZipFile, ET.ParseError) as exc:
                print(f"Search extraction skipped: {name}: {exc}")
                search_skipped.append(name)
    shards = []
    batch = []
    batch_size = 0
    def flush():
        if not batch:
            return
        name = f"search-{len(shards)}.json"
        (OUT / name).write_text(json.dumps(batch, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        shards.append(name)
    for entry in search_entries:
        size = len(json.dumps(entry, ensure_ascii=False).encode("utf-8"))
        if batch and batch_size + size > 2 * 1024 * 1024:
            flush()
            batch = []
            batch_size = 0
        batch.append(entry)
        batch_size += size
    flush()
    (OUT / "search-index.json").write_text(json.dumps({"commit": commit, "shards": shards, "count": len(search_entries), "skipped": len(search_skipped)}, ensure_ascii=False), encoding="utf-8")
    print(f"Content search: {len(search_entries)} files, {len(shards)} shards, {len(search_skipped)} skipped.")
    (OUT / "manifest.json").write_text(json.dumps({"commit": commit, "files": files}, ensure_ascii=False), encoding="utf-8")
    print(f"Indexed {len(files)} files; copied {sum(f['local'] for f in files)} files.")

if __name__ == "__main__":
    main()

