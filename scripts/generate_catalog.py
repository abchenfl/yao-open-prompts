#!/usr/bin/env python3
import sys
from collections import defaultdict
from pathlib import Path

from shared import ROOT, PROMPTS_DIR, CATEGORY_ORDER, collect_prompt_files, parse_frontmatter

CATALOG = ROOT / 'CATALOG.md'

CATEGORY_DESCRIPTIONS = {
    'AI方法': '元提示词、反编译、网页逆向和提示词工程方法。',
    'AI工作': '面向企业、合同、销售、客服、产品原型、PPT、网页等生产力场景。',
    'AI学习': '学习方法、记忆术、费曼提问、习惯养成和学习助理。',
    'AI生活': '健康、亲子歌曲等生活场景。',
    'AI教育': '儿童教育、互动学习页面和小游戏创作。',
    'AI内容': '写作、润色、标题、公众号 HTML、视频、图像和 PPT 创意。',
    'AI编程': '架构设计和编程协作。',
    'AI营销': 'GEO 内容生成、改写、Schema.org 结构化数据和营销增长。',
    'AI思考': '批判思维、记忆、标题和思维类灵感提示词。',
}


def main():
    if not PROMPTS_DIR.is_dir():
        print(f'Error: prompts directory not found: {PROMPTS_DIR}', file=sys.stderr)
        sys.exit(1)
    entries = []
    skipped = []
    for path in collect_prompt_files():
        fm, _ = parse_frontmatter(path)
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
