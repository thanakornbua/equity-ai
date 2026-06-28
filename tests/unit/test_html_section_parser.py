"""Unit tests for the HTML section parser."""

from pathlib import Path

import pytest
from equity_infra.parsing import HtmlFilingParser

FIXTURE = Path("tests/fixtures/sec/sample_10k.html")


@pytest.fixture()
def parsed():
    """Parse the sample 10-K fixture once for all tests."""
    html = FIXTURE.read_bytes()
    return HtmlFilingParser().parse(html)


def test_parser_finds_major_parts(parsed):
    canonical_names = {s.canonical_name for s in parsed.sections}
    assert "part_1" in canonical_names
    assert "part_2" in canonical_names
    assert "part_3" in canonical_names
    assert "part_4" in canonical_names


def test_parser_finds_items(parsed):
    canonical_names = {s.canonical_name for s in parsed.sections}
    assert "item_1" in canonical_names
    assert "item_1a" in canonical_names
    assert "item_2" in canonical_names
    assert "item_7" in canonical_names
    assert "item_15" in canonical_names


def test_sections_have_unique_sequences(parsed):
    sequences = [s.sequence for s in parsed.sections]
    assert len(sequences) == len(set(sequences))


def test_sections_are_ordered_by_sequence(parsed):
    sequences = [s.sequence for s in parsed.sections]
    assert sequences == sorted(sequences)


def test_item_sections_link_to_part_parent(parsed):
    item_1 = next(s for s in parsed.sections if s.canonical_name == "item_1")
    part_1 = next(s for s in parsed.sections if s.canonical_name == "part_1")
    assert item_1.parent_sequence == part_1.sequence


def test_item_7_links_to_part_2(parsed):
    item_7 = next(s for s in parsed.sections if s.canonical_name == "item_7")
    part_2 = next(s for s in parsed.sections if s.canonical_name == "part_2")
    assert item_7.parent_sequence == part_2.sequence


def test_business_section_has_body_text(parsed):
    item_1 = next(s for s in parsed.sections if s.canonical_name == "item_1")
    assert "Apple" in item_1.body_text
    assert "smartphone" in item_1.body_text.lower()


def test_risk_factors_section_has_body_text(parsed):
    item_1a = next(s for s in parsed.sections if s.canonical_name == "item_1a")
    assert "risk" in item_1a.body_text.lower()
    assert len(item_1a.body_text) > 100


def test_all_sections_produce_chunks(parsed):
    sections_with_body = [s for s in parsed.sections if s.body_text.strip()]
    for section in sections_with_body:
        assert len(section.chunks) >= 1, f"{section.canonical_name} has no chunks"


def test_chunks_have_positive_token_counts(parsed):
    for section in parsed.sections:
        for chunk in section.chunks:
            assert chunk.token_count > 0


def test_chunk_indices_are_sequential_per_section(parsed):
    for section in parsed.sections:
        indices = [c.chunk_index for c in section.chunks]
        assert indices == list(range(len(indices)))


def test_chunk_text_is_non_empty(parsed):
    for section in parsed.sections:
        for chunk in section.chunks:
            assert chunk.text.strip()


def test_total_chunks_covers_key_content(parsed):
    all_text = " ".join(c.text for s in parsed.sections for c in s.chunks)
    assert "Apple" in all_text
    assert "iPhone" in all_text
    assert "risk" in all_text.lower()


def test_parse_empty_html_returns_no_sections():
    result = HtmlFilingParser().parse(b"<html><body></body></html>")
    assert result.sections == []


def test_parse_headings_only_produces_sections_with_empty_body():
    html = b"<html><body><h1>PART I</h1><h2>Item 1. Business</h2></body></html>"
    result = HtmlFilingParser().parse(html)
    assert any(s.canonical_name == "part_1" for s in result.sections)
    assert any(s.canonical_name == "item_1" for s in result.sections)
