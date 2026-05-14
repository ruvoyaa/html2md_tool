from __future__ import annotations

from dataclasses import dataclass

import requests
from bs4 import BeautifulSoup, Tag
from markdownify import markdownify as to_markdown


REQUEST_TIMEOUT = 20
REMOVABLE_TAGS = ("script", "style", "noscript", "svg", "form", "iframe")
CONTENT_CANDIDATES = ("main", "article", "[role='main']", "section", "body")


@dataclass(slots=True)
class PageData:
    url: str
    title: str
    headings: list[str]
    main_text_markdown: str


def parse_url(url: str) -> PageData:
    response = requests.get(url, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()

    content_type = response.headers.get("Content-Type", "")
    if "text/html" not in content_type:
        raise ValueError(f"URL does not point to HTML content: {content_type}")

    soup = BeautifulSoup(response.text, "html.parser")
    cleanup_soup(soup)

    title = extract_title(soup)
    headings = extract_headings(soup)
    main_block = extract_main_block(soup)
    main_text_markdown = to_markdown(str(main_block), heading_style="ATX").strip()

    if not main_text_markdown:
        raise ValueError("Failed to extract main text from HTML page")

    return PageData(
        url=url,
        title=title,
        headings=headings,
        main_text_markdown=main_text_markdown,
    )


def cleanup_soup(soup: BeautifulSoup) -> None:
    for tag_name in REMOVABLE_TAGS:
        for tag in soup.find_all(tag_name):
            tag.decompose()


def extract_title(soup: BeautifulSoup) -> str:
    if soup.title and soup.title.string:
        return soup.title.string.strip()

    first_heading = soup.find(["h1", "h2", "h3"])
    if first_heading:
        return first_heading.get_text(" ", strip=True)

    return "Untitled page"


def extract_headings(soup: BeautifulSoup) -> list[str]:
    headings: list[str] = []

    for heading in soup.find_all(["h1", "h2", "h3"]):
        text = heading.get_text(" ", strip=True)
        if text and text not in headings:
            headings.append(text)

    return headings


def extract_main_block(soup: BeautifulSoup) -> Tag:
    candidates: list[Tag] = []

    for selector in CONTENT_CANDIDATES:
        for tag in soup.select(selector):
            if isinstance(tag, Tag):
                candidates.append(tag)

    if not candidates and soup.body:
        return soup.body

    if not candidates:
        raise ValueError("HTML document does not contain a parseable body")

    return max(candidates, key=text_weight)


def text_weight(tag: Tag) -> int:
    return len(tag.get_text(" ", strip=True))
