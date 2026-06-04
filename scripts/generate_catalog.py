#!/usr/bin/env python3
import sys
from pathlib import Path
from collections import defaultdict

from config import ROOT, PROMPTS_DIR, CATEGORY_ORDER, CATEGORY_DESCRIPTIONS

CATALOG = ROOT / 'CATALOG.md'


def parse_frontmatter(path: Path):
    try:
        text = path.read_text(encoding='utf-8')
    except (OSError, UnicodeDecodeError) as exc:
        print(f'Warning: cannot read {path}: {exc}', file=sys.stderr)
        return None
    if not text.startswith('---\n'):
        return None
    end = text.find('\n---\n', 4)
    if end == -1:
        return None
    data = {}
    for line in text[4:end].splitlines():
        if ':' not in line:
            continue
        key, value = line.split(':', 1)
        value = value.strip().strip('"')
        data[key.strip()] = value
    return data


def main():
    if not PROMPTS_DIR.is_dir():
        print(f'Error: prompts directory not found: {PROMPTS_DIR}', file=sys.stderr)
        sys.exit(1)
    entries = []
    skipped = []
    for path in sorted(PROMPTS_DIR.rglob('*.md')):
        if path.name == 'README.md':
            continue
        fm = parse_frontmatter(path)
        if not fm:
            skipped.append(path.relative_to(ROOT).as_posix())
            continue
        rel = path.relative_to(ROOT).as_posix()
        entries.append((rel, fm))
    if skipped:
        print(f'Warning: skipped {len(skipped)} file(s) without valid frontmatter:', file=sys.stderr)
        for s in skipped:
            print(f'  - {s}', file=sys.stderr)

    counts = defaultdict(int)
    for _, fm in entries:
        counts[fm.get('category', '')] += 1

    cat_rows = []
    for cat in CATEGORY_ORDER:
        if counts[cat]:
            cat_rows.append(f'| {cat} | {counts[cat]} | {CATEGORY_DESCRIPTIONS[cat]} |')

    item_rows = []
    for rel, fm in entries:
        item_rows.append(
            f'| {fm.get("category", "")} | {fm.get("subcategory", "")} | '
            f'[{fm.get("title", Path(rel).stem)}]({rel}) | {fm.get("status", "")} | '
            f'{fm.get("tags", "").split(",")[0].strip()} |'
        )

    try:
        CATALOG.write_text(
            '# 提示词目录\n\n'
            f'当前共拆分出 **{len(entries)}** 个提示词文件。\n\n'
            '## 分类统计\n\n'
            '| 分类 | 数量 | 说明 |\n'
            '| --- | ---: | --- |\n'
            + '\n'.join(cat_rows)
            + '\n\n## 全量索引\n\n'
            '| 分类 | 子类 | 标题 | 状态 | 主标签 |\n'
            '| --- | --- | --- | --- | --- |\n'
            + '\n'.join(item_rows)
            + '\n',
            encoding='utf-8',
        )
    except OSError as exc:
        print(f'Error: failed to write {CATALOG}: {exc}', file=sys.stderr)
        sys.exit(1)
    print(f'Generated {CATALOG.relative_to(ROOT)} with {len(entries)} entries.')


if __name__ == '__main__':
    main()
