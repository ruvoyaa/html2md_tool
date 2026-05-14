from __future__ import annotations

from pathlib import Path
from urllib.parse import parse_qsl, urlparse

from app.parser import PageData


def export_markdown(page_data: PageData, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)

    file_name = build_file_name(page_data.url)
    file_path = output_dir / file_name
    file_path.write_text(render_markdown(page_data), encoding="utf-8")
    return file_path


def build_file_name(url: str) -> str:
    parsed = urlparse(url)

    parts = [parsed.netloc, parsed.path.strip("/").replace("/", "-")]
    query = "-".join(f"{key}-{value}" for key, value in parse_qsl(parsed.query))
    if query:
        parts.append(query)

    raw_name = "-".join(part for part in parts if part)
    safe_name = slugify(raw_name or "page")
    return f"{safe_name}.md"


def slugify(value: str) -> str:
    allowed = []
    previous_dash = False

    for char in value.lower():
        if char.isalnum():
            allowed.append(char)
            previous_dash = False
            continue

        if not previous_dash:
            allowed.append("-")
            previous_dash = True

    result = "".join(allowed).strip("-")
    return result or "page"


def render_markdown(page_data: PageData) -> str:
    headings_block = "\n".join(f"- {heading}" for heading in page_data.headings) or "- not found"

    return (
        f"# {page_data.title}\n\n"
        f"URL: {page_data.url}\n\n"
        f"## Headings\n\n"
        f"{headings_block}\n\n"
        f"## Main Content\n\n"
        f"{page_data.main_text_markdown}\n"
    )
