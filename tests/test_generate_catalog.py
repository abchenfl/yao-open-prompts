"""Unit tests for scripts/generate_catalog.py."""

import sys
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import generate_catalog


class TestParseFrontmatter:
    """Tests for generate_catalog.parse_frontmatter."""

    def test_valid_frontmatter(self, valid_prompt_file):
        fm = generate_catalog.parse_frontmatter(valid_prompt_file)
        assert fm is not None
        assert fm["title"] == "Test Prompt"
        assert fm["category"] == "AI方法"

    def test_no_frontmatter_returns_none(self, prompt_no_frontmatter):
        fm = generate_catalog.parse_frontmatter(prompt_no_frontmatter)
        assert fm is None

    def test_broken_end_marker(self, tmp_repo):
        path = tmp_repo / "prompts" / "01-ai-methods" / "broken.md"
        path.write_text("---\ntitle: Broken\nstill going\n", encoding="utf-8")
        fm = generate_catalog.parse_frontmatter(path)
        assert fm is None

    def test_colon_in_value(self, tmp_repo):
        path = tmp_repo / "prompts" / "01-ai-methods" / "colon.md"
        path.write_text(
            '---\ntitle: "has:colon"\ncategory: "AI方法"\n---\n# Body\n',
            encoding="utf-8",
        )
        fm = generate_catalog.parse_frontmatter(path)
        assert fm["title"] == "has:colon"


class TestMain:
    """Tests for generate_catalog.main."""

    def test_generates_catalog(self, tmp_repo, valid_prompt_file, capsys):
        catalog = tmp_repo / "CATALOG.md"
        with patch.object(generate_catalog, "ROOT", tmp_repo), \
             patch.object(generate_catalog, "PROMPTS", tmp_repo / "prompts"), \
             patch.object(generate_catalog, "CATALOG", catalog):
            generate_catalog.main()
        out = capsys.readouterr().out
        assert "Generated" in out
        assert "1 entries" in out

        content = catalog.read_text(encoding="utf-8")
        assert "# 提示词目录" in content
        assert "Test Prompt" in content
        assert "AI方法" in content

    def test_skips_files_without_frontmatter(self, tmp_repo, prompt_no_frontmatter, capsys):
        catalog = tmp_repo / "CATALOG.md"
        with patch.object(generate_catalog, "ROOT", tmp_repo), \
             patch.object(generate_catalog, "PROMPTS", tmp_repo / "prompts"), \
             patch.object(generate_catalog, "CATALOG", catalog):
            generate_catalog.main()
        out = capsys.readouterr().out
        assert "0 entries" in out

    def test_category_counts(self, tmp_repo, capsys):
        """Multiple files in the same category produce correct count."""
        for i in range(3):
            path = tmp_repo / "prompts" / "01-ai-methods" / f"p{i}.md"
            path.write_text(
                f'---\ntitle: "Prompt {i}"\ncategory: "AI方法"\nsubcategory: "x"\n'
                f'source_section: "x"\nauthor: "x"\nversion: "1"\nstatus: "active"\n'
                f'tags: "tag{i}"\n---\n# P{i}\n',
                encoding="utf-8",
            )
        catalog = tmp_repo / "CATALOG.md"
        with patch.object(generate_catalog, "ROOT", tmp_repo), \
             patch.object(generate_catalog, "PROMPTS", tmp_repo / "prompts"), \
             patch.object(generate_catalog, "CATALOG", catalog):
            generate_catalog.main()
        content = catalog.read_text(encoding="utf-8")
        assert "| AI方法 | 3 |" in content

    def test_readme_excluded(self, tmp_repo, capsys):
        """README.md in prompts subdirectory is excluded."""
        readme = tmp_repo / "prompts" / "01-ai-methods" / "README.md"
        readme.write_text("---\ntitle: Readme\ncategory: AI方法\n---\n", encoding="utf-8")
        catalog = tmp_repo / "CATALOG.md"
        with patch.object(generate_catalog, "ROOT", tmp_repo), \
             patch.object(generate_catalog, "PROMPTS", tmp_repo / "prompts"), \
             patch.object(generate_catalog, "CATALOG", catalog):
            generate_catalog.main()
        out = capsys.readouterr().out
        assert "0 entries" in out

    def test_tags_column_uses_first_tag(self, tmp_repo, valid_prompt_file, capsys):
        """The catalog uses only the first tag."""
        catalog = tmp_repo / "CATALOG.md"
        with patch.object(generate_catalog, "ROOT", tmp_repo), \
             patch.object(generate_catalog, "PROMPTS", tmp_repo / "prompts"), \
             patch.object(generate_catalog, "CATALOG", catalog):
            generate_catalog.main()
        content = catalog.read_text(encoding="utf-8")
        # First tag from "test, demo" is "test"
        assert "test |" in content

    def test_total_count_in_header(self, tmp_repo, valid_prompt_file, capsys):
        """The header shows the correct total count."""
        catalog = tmp_repo / "CATALOG.md"
        with patch.object(generate_catalog, "ROOT", tmp_repo), \
             patch.object(generate_catalog, "PROMPTS", tmp_repo / "prompts"), \
             patch.object(generate_catalog, "CATALOG", catalog):
            generate_catalog.main()
        content = catalog.read_text(encoding="utf-8")
        assert "**1**" in content
