"""Unit tests for scripts/check_repo.py."""

import sys
from pathlib import Path
from unittest.mock import patch

import pytest

# Make scripts importable
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_repo


class TestParseFrontmatter:
    """Tests for check_repo.parse_frontmatter."""

    def test_valid_frontmatter(self, valid_prompt_file):
        fm, body = check_repo.parse_frontmatter(valid_prompt_file)
        assert fm is not None
        assert fm["title"] == "Test Prompt"
        assert fm["category"] == "AI方法"
        assert fm["status"] == "active"
        assert fm["tags"] == "test, demo"

    def test_no_frontmatter(self, prompt_no_frontmatter):
        fm, body = check_repo.parse_frontmatter(prompt_no_frontmatter)
        assert fm is None
        assert "No Frontmatter" in body

    def test_incomplete_frontmatter_delimiter(self, tmp_repo):
        """File starts with --- but no closing ---."""
        path = tmp_repo / "prompts" / "01-ai-methods" / "broken.md"
        path.write_text("---\ntitle: Broken\nNo end marker\n", encoding="utf-8")
        fm, body = check_repo.parse_frontmatter(path)
        assert fm is None

    def test_frontmatter_with_colon_in_value(self, tmp_repo):
        """Value containing colons should be parsed correctly."""
        path = tmp_repo / "prompts" / "01-ai-methods" / "colon.md"
        path.write_text(
            '---\ntitle: "URL: https://example.com"\ncategory: "AI方法"\n'
            'subcategory: "test"\nsource_section: "01"\nauthor: "a"\n'
            'version: "1"\nstatus: "active"\ntags: "t"\n---\n# Body\n',
            encoding="utf-8",
        )
        fm, body = check_repo.parse_frontmatter(path)
        assert fm is not None
        assert fm["title"] == "URL: https://example.com"

    def test_frontmatter_strips_quotes(self, valid_prompt_file):
        fm, _ = check_repo.parse_frontmatter(valid_prompt_file)
        # Values should have surrounding quotes stripped
        assert fm["version"] == "V1.0"

    def test_line_without_colon_skipped(self, tmp_repo):
        """Lines without a colon in frontmatter block are ignored."""
        path = tmp_repo / "prompts" / "01-ai-methods" / "nocolon.md"
        path.write_text(
            '---\ntitle: "OK"\nno-colon-line\ncategory: "AI方法"\n'
            'subcategory: "x"\nsource_section: "x"\nauthor: "x"\n'
            'version: "1"\nstatus: "active"\ntags: "x"\n---\n# Body\n',
            encoding="utf-8",
        )
        fm, _ = check_repo.parse_frontmatter(path)
        assert fm is not None
        assert "no-colon-line" not in fm


class TestMain:
    """Tests for check_repo.main using patched ROOT."""

    def test_valid_file_passes(self, tmp_repo, valid_prompt_file, capsys):
        with patch.object(check_repo, "ROOT", tmp_repo), \
             patch.object(check_repo, "PROMPTS", tmp_repo / "prompts"):
            check_repo.main()
        out = capsys.readouterr().out
        assert "OK" in out
        assert "Checked 1 prompt files" in out

    def test_missing_frontmatter_reports_error(self, tmp_repo, prompt_no_frontmatter, capsys):
        with patch.object(check_repo, "ROOT", tmp_repo), \
             patch.object(check_repo, "PROMPTS", tmp_repo / "prompts"), \
             pytest.raises(SystemExit) as exc_info:
            check_repo.main()
        assert exc_info.value.code == 1
        out = capsys.readouterr().out
        assert "missing frontmatter" in out

    def test_missing_required_fields_reports_error(self, tmp_repo, prompt_missing_fields, capsys):
        with patch.object(check_repo, "ROOT", tmp_repo), \
             patch.object(check_repo, "PROMPTS", tmp_repo / "prompts"), \
             pytest.raises(SystemExit) as exc_info:
            check_repo.main()
        assert exc_info.value.code == 1
        out = capsys.readouterr().out
        assert "missing subcategory" in out

    def test_invalid_status_reports_error(self, tmp_repo, prompt_invalid_status, capsys):
        with patch.object(check_repo, "ROOT", tmp_repo), \
             patch.object(check_repo, "PROMPTS", tmp_repo / "prompts"), \
             pytest.raises(SystemExit) as exc_info:
            check_repo.main()
        assert exc_info.value.code == 1
        out = capsys.readouterr().out
        assert "invalid status" in out

    def test_feishu_span_reports_error(self, tmp_repo, prompt_with_span, capsys):
        with patch.object(check_repo, "ROOT", tmp_repo), \
             patch.object(check_repo, "PROMPTS", tmp_repo / "prompts"), \
             pytest.raises(SystemExit) as exc_info:
            check_repo.main()
        assert exc_info.value.code == 1
        out = capsys.readouterr().out
        assert "Feishu span style" in out

    def test_duplicate_title_warning(self, tmp_repo, valid_prompt_file, capsys):
        """Two files with the same title produce a warning."""
        dup = tmp_repo / "prompts" / "01-ai-methods" / "dup.md"
        dup.write_text(valid_prompt_file.read_text(encoding="utf-8"), encoding="utf-8")
        with patch.object(check_repo, "ROOT", tmp_repo), \
             patch.object(check_repo, "PROMPTS", tmp_repo / "prompts"):
            check_repo.main()
        out = capsys.readouterr().out
        assert "duplicate title" in out

    def test_attachment_reference_warning(self, tmp_repo, capsys):
        """Original attachment references produce a warning."""
        path = tmp_repo / "prompts" / "01-ai-methods" / "attach.md"
        path.write_text(
            '---\ntitle: "Attach"\ncategory: "AI方法"\nsubcategory: "x"\n'
            'source_section: "x"\nauthor: "x"\nversion: "1"\nstatus: "active"\ntags: "x"\n'
            '---\n# Attach\n\nimages/《姚金刚提示词合集》ref\n',
            encoding="utf-8",
        )
        with patch.object(check_repo, "ROOT", tmp_repo), \
             patch.object(check_repo, "PROMPTS", tmp_repo / "prompts"):
            check_repo.main()
        out = capsys.readouterr().out
        assert "original attachment reference" in out

    def test_readme_excluded(self, tmp_repo, capsys):
        """README.md files in prompts/ are skipped."""
        readme = tmp_repo / "prompts" / "README.md"
        readme.write_text("# Readme\n", encoding="utf-8")
        with patch.object(check_repo, "ROOT", tmp_repo), \
             patch.object(check_repo, "PROMPTS", tmp_repo / "prompts"):
            check_repo.main()
        out = capsys.readouterr().out
        assert "Checked 0 prompt files" in out
