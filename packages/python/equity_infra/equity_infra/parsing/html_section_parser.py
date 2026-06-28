"""HTML section parser for SEC EDGAR filings."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from bs4 import BeautifulSoup, NavigableString, Tag

# SEC 10-K canonical section patterns ordered by specificity
_ITEM_PATTERN = re.compile(
    r"^(?:ITEM|Item)\s+(\d+[A-Za-z]?)[\.\s]",
    re.IGNORECASE,
)
_PART_PATTERN = re.compile(
    r"^(?:PART|Part)\s+([IVXivx]+)\b",
    re.IGNORECASE,
)

_PART_ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5}

# Target chunk size in characters; roughly 125 tokens at ~4 chars/token
_CHUNK_SIZE = 500
# Overlap between consecutive chunks so context is not lost at boundaries
_CHUNK_OVERLAP = 80


@dataclass
class ParsedChunk:
    """One retrieval-sized text segment."""

    chunk_index: int
    text: str
    token_count: int


@dataclass
class ParsedSection:
    """One logical section extracted from a filing."""

    sequence: int
    canonical_name: str
    heading: str
    body_text: str
    parent_sequence: int | None
    chunks: list[ParsedChunk] = field(default_factory=list)


@dataclass
class ParsedFiling:
    """Result of parsing one SEC filing HTML document."""

    sections: list[ParsedSection]

    @property
    def total_chunks(self) -> int:
        return sum(len(s.chunks) for s in self.sections)


class HtmlFilingParser:
    """Parses SEC EDGAR HTML filings into sections and retrieval chunks."""

    def parse(self, html: bytes) -> ParsedFiling:
        """Parse raw HTML bytes into structured sections with text chunks."""

        soup = BeautifulSoup(html, "lxml")
        _remove_noise(soup)
        text_blocks = _extract_text_blocks(soup)
        sections = _build_sections(text_blocks)
        for section in sections:
            section.chunks = _chunk_text(section.body_text)
        return ParsedFiling(sections=sections)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _remove_noise(soup: BeautifulSoup) -> None:
    """Remove non-content elements from the soup in-place."""

    for tag in soup(["script", "style", "meta", "link", "noscript", "head"]):
        tag.decompose()
    # Remove XBRL hidden elements common in iXBRL filings
    for tag in soup.find_all(attrs={"style": re.compile(r"display\s*:\s*none", re.I)}):
        tag.decompose()


def _extract_text_blocks(soup: BeautifulSoup) -> list[tuple[str, bool]]:
    """Extract (text, is_heading) pairs from the soup in document order.

    Heading detection uses tag type (h1-h4), alignment/weight CSS, and
    text pattern matching for SEC section names.
    """

    blocks: list[tuple[str, bool]] = []
    body = soup.find("body") or soup

    for element in body.descendants:
        if not isinstance(element, Tag):
            continue
        # Only process block-level or heading elements; skip inline children
        if element.name not in {
            "h1", "h2", "h3", "h4", "h5",
            "p", "div", "td", "tr", "li", "span",
        }:
            continue
        # Skip if this element is an ancestor that will be visited again
        if element.find(["h1", "h2", "h3", "h4", "p", "div", "li"]):
            continue

        raw = element.get_text(separator=" ", strip=True)
        text = _collapse_whitespace(raw)
        if not text:
            continue

        is_heading = (
            element.name in {"h1", "h2", "h3", "h4", "h5"}
            or _looks_like_heading(text, element)
        )
        blocks.append((text, is_heading))

    return blocks


def _looks_like_heading(text: str, element: Tag) -> bool:
    """Return True if non-heading element text reads like a section title."""

    if len(text) > 120:
        return False
    if _ITEM_PATTERN.match(text) or _PART_PATTERN.match(text):
        return True
    style = str(element.get("style", "")).lower()
    if "font-weight" in style and ("bold" in style or "700" in style or "800" in style):
        return _ITEM_PATTERN.match(text) is not None or _PART_PATTERN.match(text) is not None
    return False


def _build_sections(blocks: list[tuple[str, bool]]) -> list[ParsedSection]:
    """Group text blocks into sections using heading markers."""

    sections: list[ParsedSection] = []
    current_heading: str | None = None
    current_body: list[str] = []
    sequence = 0
    # Track the last PART heading sequence for parent linkage
    last_part_sequence: int | None = None

    def _flush(heading: str, body_parts: list[str], seq: int) -> ParsedSection:
        body = " ".join(body_parts).strip()
        canonical = _canonical_name(heading)
        parent_seq: int | None = None
        if _ITEM_PATTERN.match(heading):
            parent_seq = last_part_sequence
        return ParsedSection(
            sequence=seq,
            canonical_name=canonical,
            heading=heading[:255],
            body_text=body,
            parent_sequence=parent_seq,
        )

    for text, is_heading in blocks:
        if is_heading:
            if current_heading is not None:
                s = _flush(current_heading, current_body, sequence)
                if _PART_PATTERN.match(current_heading):
                    last_part_sequence = sequence
                sections.append(s)
                sequence += 1
            current_heading = text
            current_body = []
        else:
            if current_heading is None:
                # Text before the first heading goes into a preamble section
                current_heading = "Preamble"
            current_body.append(text)

    if current_heading is not None:
        sections.append(_flush(current_heading, current_body, sequence))

    return sections


def _canonical_name(heading: str) -> str:
    """Derive a stable snake_case canonical name from a heading string."""

    item_match = _ITEM_PATTERN.match(heading)
    if item_match:
        item_num = item_match.group(1).lower().replace(".", "")
        return f"item_{item_num}"

    part_match = _PART_PATTERN.match(heading)
    if part_match:
        roman = part_match.group(1).upper()
        num = _PART_ROMAN.get(roman, roman)
        return f"part_{num}"

    # Generic fallback: lowercase words joined by underscore, max 40 chars
    clean = re.sub(r"[^a-z0-9\s]", "", heading.lower())
    words = clean.split()[:5]
    return "_".join(words) or "section"


def _chunk_text(text: str) -> list[ParsedChunk]:
    """Split text into overlapping chunks with estimated token counts."""

    if not text:
        return []

    # Split at sentence boundaries (`. `, `? `, `! `) to avoid mid-sentence cuts
    sentences = re.split(r"(?<=[.?!])\s+", text)
    chunks: list[ParsedChunk] = []
    chunk_index = 0
    current: list[str] = []
    current_len = 0

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
        if current_len + len(sentence) > _CHUNK_SIZE and current:
            chunk_text = " ".join(current).strip()
            chunks.append(
                ParsedChunk(
                    chunk_index=chunk_index,
                    text=chunk_text,
                    token_count=max(1, len(chunk_text) // 4),
                )
            )
            chunk_index += 1
            # Retain overlap: keep last sentence(s) up to _CHUNK_OVERLAP chars
            overlap: list[str] = []
            overlap_len = 0
            for s in reversed(current):
                if overlap_len + len(s) > _CHUNK_OVERLAP:
                    break
                overlap.insert(0, s)
                overlap_len += len(s)
            current = overlap
            current_len = overlap_len
        current.append(sentence)
        current_len += len(sentence)

    if current:
        chunk_text = " ".join(current).strip()
        chunks.append(
            ParsedChunk(
                chunk_index=chunk_index,
                text=chunk_text,
                token_count=max(1, len(chunk_text) // 4),
            )
        )

    return chunks


def _collapse_whitespace(text: str) -> str:
    """Collapse multiple whitespace characters into single spaces."""

    return re.sub(r"\s+", " ", text).strip()
