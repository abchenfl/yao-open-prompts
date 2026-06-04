"""Shared fixtures for unit tests."""

from pathlib import Path

import pytest


@pytest.fixture()
def tmp_repo(tmp_path):
    """Create a minimal repo structure under tmp_path for testing."""
    prompts_dir = tmp_path / "prompts" / "01-ai-methods"
    prompts_dir.mkdir(parents=True)
    return tmp_path


@pytest.fixture()
def valid_prompt_file(tmp_repo):
    """Write a valid prompt markdown file and return its path."""
    content = (
        '---\n'
        'title: "Test Prompt"\n'
        'category: "AI方法"\n'
        'subcategory: "元提示词"\n'
        'source_section: "05-Prompts/Meta"\n'
        'author: "Author"\n'
        'version: "V1.0"\n'
        'created: "2026-01-01"\n'
        'status: "active"\n'
        'tags: "test, demo"\n'
        '---\n'
        '# Test Prompt\n\n'
        '## 简介\n\n'
        'This is a test prompt description.\n\n'
        '## Prompt\n\n'
        'Hello world.\n'
    )
    path = tmp_repo / "prompts" / "01-ai-methods" / "test-prompt.md"
    path.write_text(content, encoding="utf-8")
    return path


@pytest.fixture()
def prompt_no_frontmatter(tmp_repo):
    """Write a prompt file without frontmatter."""
    content = "# No Frontmatter\n\nJust plain text.\n"
    path = tmp_repo / "prompts" / "01-ai-methods" / "no-frontmatter.md"
    path.write_text(content, encoding="utf-8")
    return path


@pytest.fixture()
def prompt_missing_fields(tmp_repo):
    """Write a prompt file with incomplete frontmatter."""
    content = (
        '---\n'
        'title: "Incomplete"\n'
        'category: "AI方法"\n'
        'status: "active"\n'
        '---\n'
        '# Incomplete\n'
    )
    path = tmp_repo / "prompts" / "01-ai-methods" / "incomplete.md"
    path.write_text(content, encoding="utf-8")
    return path


@pytest.fixture()
def prompt_invalid_status(tmp_repo):
    """Write a prompt file with an invalid status value."""
    content = (
        '---\n'
        'title: "Bad Status"\n'
        'category: "AI方法"\n'
        'subcategory: "元提示词"\n'
        'source_section: "05-Prompts/Meta"\n'
        'author: "Author"\n'
        'version: "V1.0"\n'
        'created: "2026-01-01"\n'
        'status: "invalid"\n'
        'tags: "test"\n'
        '---\n'
        '# Bad Status\n'
    )
    path = tmp_repo / "prompts" / "01-ai-methods" / "bad-status.md"
    path.write_text(content, encoding="utf-8")
    return path


@pytest.fixture()
def prompt_with_span(tmp_repo):
    """Write a prompt file that contains Feishu span styles."""
    content = (
        '---\n'
        'title: "Span Prompt"\n'
        'category: "AI方法"\n'
        'subcategory: "元提示词"\n'
        'source_section: "05-Prompts/Meta"\n'
        'author: "Author"\n'
        'version: "V1.0"\n'
        'created: "2026-01-01"\n'
        'status: "active"\n'
        'tags: "test"\n'
        '---\n'
        '# Span\n\n'
        '<span style="color:red">bad</span>\n'
    )
    path = tmp_repo / "prompts" / "01-ai-methods" / "span-prompt.md"
    path.write_text(content, encoding="utf-8")
    return path
