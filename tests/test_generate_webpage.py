"""Unit tests for scripts/generate_webpage.py."""

import sys
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import generate_webpage
from generate_webpage import (
    Prompt,
    build_category_cards,
    build_featured,
    build_prompt_card,
    build_sections,
    extract_description,
    html_attrs,
    parse_frontmatter,
    tag_list,
)


def _make_prompt(**kwargs) -> Prompt:
    defaults = dict(
        title="Test",
        category="AI方法",
        subcategory="元提示词",
        version="V1.0",
        tags=["tag1", "tag2"],
        description="A test prompt.",
        rel_path="prompts/01-ai-methods/test.md",
        github_url="https://github.com/yaojingang/yao-open-prompts/blob/main/prompts/01-ai-methods/test.md",
        slug="test",
    )
    defaults.update(kwargs)
    return Prompt(**defaults)


class TestParseFrontmatter:
    """Tests for generate_webpage.parse_frontmatter."""

    def test_valid_frontmatter(self, valid_prompt_file):
        fm, body = parse_frontmatter(valid_prompt_file)
        assert fm["title"] == "Test Prompt"
        assert fm["category"] == "AI方法"
        assert "# Test Prompt" in body

    def test_no_frontmatter(self, prompt_no_frontmatter):
        fm, body = parse_frontmatter(prompt_no_frontmatter)
        assert fm == {}
        assert "No Frontmatter" in body

    def test_broken_end_marker(self, tmp_repo):
        path = tmp_repo / "prompts" / "01-ai-methods" / "broken.md"
        path.write_text("---\ntitle: Broken\n", encoding="utf-8")
        fm, body = parse_frontmatter(path)
        assert fm == {}


class TestExtractDescription:
    """Tests for extract_description."""

    def test_extracts_intro_section(self):
        body = "## 简介\n\nThis is the intro.\n\n## Prompt\n\nHello.\n"
        assert extract_description(body) == "This is the intro."

    def test_multiline_intro(self):
        body = "## 简介\n\nLine one.\nLine two.\n\n## Prompt\n"
        result = extract_description(body)
        assert "Line one." in result
        assert "Line two." in result

    def test_no_intro_section(self):
        body = "## Prompt\n\nJust content.\n"
        assert extract_description(body) == ""

    def test_intro_at_end_of_file(self):
        body = "## 简介\n\nOnly section, no trailing ##.\n"
        assert extract_description(body) == "Only section, no trailing ##."

    def test_whitespace_collapsed(self):
        body = "## 简介\n\n  Lots   of   spaces.  \n\n## Prompt\n"
        assert extract_description(body) == "Lots of spaces."


class TestHtmlAttrs:
    """Tests for html_attrs."""

    def test_simple_attrs(self):
        result = html_attrs({"class": "box", "id": "main"})
        assert 'class="box"' in result
        assert 'id="main"' in result

    def test_escapes_quotes(self):
        result = html_attrs({"data-val": 'say "hello"'})
        assert "&quot;" in result

    def test_empty_dict(self):
        assert html_attrs({}) == ""

    def test_escapes_ampersand(self):
        result = html_attrs({"href": "a&b"})
        assert "&amp;" in result


class TestTagList:
    """Tests for tag_list."""

    def test_renders_tags(self):
        result = tag_list(["alpha", "beta"])
        assert "<span>alpha</span>" in result
        assert "<span>beta</span>" in result

    def test_limits_to_three(self):
        result = tag_list(["a", "b", "c", "d", "e"])
        assert result.count("<span>") == 3

    def test_empty_list(self):
        assert tag_list([]) == ""

    def test_escapes_html(self):
        result = tag_list(["<script>"])
        assert "&lt;script&gt;" in result


class TestBuildCategoryCards:
    """Tests for build_category_cards."""

    def test_generates_all_categories(self):
        counts = {cat: 5 for cat in generate_webpage.CATEGORY_ORDER}
        result = build_category_cards(counts, 45)
        for cat in generate_webpage.CATEGORY_ORDER:
            assert cat in result

    def test_zero_total_no_crash(self):
        counts = {cat: 0 for cat in generate_webpage.CATEGORY_ORDER}
        result = build_category_cards(counts, 0)
        assert "0% of library" in result

    def test_missing_category_gets_zero(self):
        counts = {"AI方法": 10}
        result = build_category_cards(counts, 10)
        assert "AI方法" in result


class TestBuildPromptCard:
    """Tests for build_prompt_card."""

    def test_renders_title_and_version(self):
        prompt = _make_prompt(title="My Title", version="V2.0")
        result = build_prompt_card(prompt, "#2563eb")
        assert "My Title" in result
        assert "V2.0" in result

    def test_truncates_long_description(self):
        long_desc = "x" * 200
        prompt = _make_prompt(description=long_desc)
        result = build_prompt_card(prompt, "#2563eb")
        assert "..." in result

    def test_short_description_not_truncated(self):
        prompt = _make_prompt(description="Short.")
        result = build_prompt_card(prompt, "#2563eb")
        assert "Short." in result
        assert "..." not in result

    def test_escapes_html_in_title(self):
        prompt = _make_prompt(title="<b>Bold</b>")
        result = build_prompt_card(prompt, "#2563eb")
        assert "&lt;b&gt;" in result


class TestBuildFeatured:
    """Tests for build_featured."""

    def test_returns_empty_if_no_matches(self):
        prompts = [_make_prompt(slug="other")]
        with patch.object(generate_webpage, "FEATURED_SLUGS", ["nonexist"]):
            result = build_featured(prompts)
        assert result == ""

    def test_renders_featured_prompt(self):
        prompts = [_make_prompt(slug="rtf-meta-prompt-system-v06", title="Featured")]
        with patch.object(generate_webpage, "FEATURED_SLUGS", ["rtf-meta-prompt-system-v06"]):
            result = build_featured(prompts)
        assert "Featured" in result
        assert "重点推荐" in result


class TestBuildSections:
    """Tests for build_sections."""

    def test_renders_sections_for_each_category(self):
        prompts = [_make_prompt(slug="rtf-meta-prompt-system-v06", category="AI方法")]
        result = build_sections(prompts)
        assert "AI方法" in result

    def test_missing_slug_skipped_gracefully(self):
        prompts = [_make_prompt(slug="nonexistent")]
        result = build_sections(prompts)
        # Should still render section headings without crashing
        for cat in generate_webpage.CATEGORY_ORDER:
            assert cat in result


class TestLoadPrompts:
    """Tests for load_prompts with mocked file system."""

    def test_loads_valid_prompts(self, tmp_repo, valid_prompt_file):
        with patch.object(generate_webpage, "ROOT", tmp_repo), \
             patch.object(generate_webpage, "PROMPTS_DIR", tmp_repo / "prompts"):
            prompts = generate_webpage.load_prompts()
        assert len(prompts) == 1
        assert prompts[0].title == "Test Prompt"
        assert prompts[0].slug == "test-prompt"
        assert prompts[0].tags == ["test", "demo"]

    def test_skips_files_without_frontmatter(self, tmp_repo, prompt_no_frontmatter):
        with patch.object(generate_webpage, "ROOT", tmp_repo), \
             patch.object(generate_webpage, "PROMPTS_DIR", tmp_repo / "prompts"):
            prompts = generate_webpage.load_prompts()
        assert len(prompts) == 0

    def test_skips_readme(self, tmp_repo):
        readme = tmp_repo / "prompts" / "01-ai-methods" / "README.md"
        readme.write_text("---\ntitle: X\ncategory: AI方法\n---\n", encoding="utf-8")
        with patch.object(generate_webpage, "ROOT", tmp_repo), \
             patch.object(generate_webpage, "PROMPTS_DIR", tmp_repo / "prompts"):
            prompts = generate_webpage.load_prompts()
        assert len(prompts) == 0

    def test_description_extracted(self, tmp_repo, valid_prompt_file):
        with patch.object(generate_webpage, "ROOT", tmp_repo), \
             patch.object(generate_webpage, "PROMPTS_DIR", tmp_repo / "prompts"):
            prompts = generate_webpage.load_prompts()
        assert prompts[0].description == "This is a test prompt description."
