#!/usr/bin/env python3

from pathlib import Path
from html import escape
import re
import markdown


ROOT = Path(__file__).resolve().parents[1]

SOURCE_DIR = ROOT / "article-md"
OUTPUT_DIR = ROOT / "article"


CSS = """
:root {
    --navy: #10243b;
    --navy-light: #193653;
    --gold: #b69a61;
    --text: #263443;
    --muted: #718092;
    --background: #ffffff;
    --border: #e7ebef;
}

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: Georgia, "Times New Roman", serif;
    color: var(--text);
    background: var(--background);
    line-height: 1.85;
}

header {
    background: var(--navy);
    color: white;
    padding: 24px 5%;
}

header a {
    color: white;
    text-decoration: none;
}

.header-title {
    font-size: 18px;
    letter-spacing: 0.5px;
}

.header-subtitle {
    color: #d4c29b;
    font-family: Arial, sans-serif;
    font-size: 11px;
    letter-spacing: 2px;
    margin-top: 5px;
}

main {
    width: min(800px, 90%);
    margin: 65px auto 100px;
}

.back-link {
    display: inline-block;
    color: var(--muted);
    font-family: Arial, sans-serif;
    font-size: 13px;
    text-decoration: none;
    margin-bottom: 35px;
}

.back-link:hover {
    color: var(--gold);
}

h1 {
    color: var(--navy);
    font-size: clamp(28px, 5vw, 40px);
    font-weight: normal;
    line-height: 1.4;
    margin-bottom: 35px;
    padding-bottom: 25px;
    border-bottom: 2px solid var(--gold);
}

h2 {
    color: var(--navy);
    font-size: 25px;
    font-weight: normal;
    margin: 45px 0 18px;
}

h3 {
    color: var(--navy-light);
    font-size: 20px;
    font-weight: normal;
    margin: 35px 0 15px;
}

p {
    margin: 18px 0;
}

a {
    color: #315879;
}

ul, ol {
    padding-left: 28px;
    margin: 18px 0;
}

li {
    margin: 7px 0;
}

blockquote {
    border-left: 3px solid var(--gold);
    padding: 12px 22px;
    margin: 25px 0;
    color: var(--muted);
    background: #f7f8fa;
}

code {
    font-family: Consolas, monospace;
    background: #f1f3f5;
    padding: 2px 5px;
    border-radius: 3px;
}

pre {
    background: #f1f3f5;
    padding: 20px;
    overflow-x: auto;
    margin: 20px 0;
}

pre code {
    padding: 0;
    background: none;
}

table {
    width: 100%;
    border-collapse: collapse;
    margin: 25px 0;
    font-size: 15px;
}

th, td {
    border: 1px solid var(--border);
    padding: 10px 14px;
    text-align: left;
}

th {
    background: #f7f8fa;
    color: var(--navy);
}

img {
    max-width: 100%;
    height: auto;
}

hr {
    border: none;
    border-top: 1px solid var(--border);
    margin: 35px 0;
}

footer {
    background: var(--navy);
    color: #c1ccd8;
    text-align: center;
    padding: 25px;
    font-family: Arial, sans-serif;
    font-size: 12px;
}

@media (max-width: 600px) {
    main {
        margin-top: 40px;
    }

    table {
        display: block;
        overflow-x: auto;
    }
}
"""


def get_title(source: str, filename: str) -> str:
    """Get the title from the first Markdown H1 heading."""

    match = re.search(r"^#\s+(.+)$", source, re.MULTILINE)

    if match:
        return match.group(1).strip()

    return Path(filename).stem


def convert_article(source_file: Path, output_file: Path):
    """Convert one Markdown article into a standalone HTML document."""

    source = source_file.read_text(encoding="utf-8")

    title = get_title(source, source_file.name)

    converter = markdown.Markdown(
        extensions=[
            "extra",
            "sane_lists",
            "toc",
        ]
    )

    content = converter.convert(source)

    document = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="theme-color" content="#10243b">
    <meta name="description" content="{escape(title)}">
    <title>{escape(title)} | Lingua Constructa</title>

    <style>
{CSS}
    </style>
</head>

<body>

<header>
    <a href="../index.html">
        <div class="header-title">Lingua Constructa</div>
        <div class="header-subtitle">
            JOURNAL OF CONSTRUCTED LANGUAGE LINGUISTICS
        </div>
    </a>
</header>

<main>
    <a class="back-link" href="../index.html">
        ← Back to ISLCL
    </a>

    <article>
        {content}
    </article>
</main>

<footer>
    Lingua Constructa<br>
    International Society for the Linguistics of Constructed Languages
</footer>

</body>
</html>
"""

    output_file.write_text(document, encoding="utf-8")

    print(f"Generated: {output_file.relative_to(ROOT)}")


def main():
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Remove previously generated HTML files.
    for old_file in OUTPUT_DIR.glob("*.html"):
        old_file.unlink()

    # Convert Markdown files in numerical order.
    source_files = sorted(
        SOURCE_DIR.glob("*.md"),
        key=lambda path: (
            int(path.stem) if path.stem.isdigit() else float("inf"),
            path.stem
        )
    )

    if not source_files:
        print("No Markdown articles found.")
        return

    for source_file in source_files:
        output_file = OUTPUT_DIR / f"{source_file.stem}.html"
        convert_article(source_file, output_file)

    print(f"Successfully generated {len(source_files)} article(s).")


if __name__ == "__main__":
    main()
