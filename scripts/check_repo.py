#!/usr/bin/env python3
import sys

from shared import ROOT, PROMPTS_DIR, collect_prompt_files, parse_frontmatter

REQUIRED = ['title', 'category', 'subcategory', 'source_section', 'author', 'version', 'status', 'tags']
VALID_STATUS = {'active', 'draft', 'third-party-review'}


def main():
    if not PROMPTS_DIR.is_dir():
        print(f'Error: prompts directory not found: {PROMPTS_DIR}', file=sys.stderr)
        sys.exit(1)
    errors = []
    warnings = []
    files = collect_prompt_files()
    titles = {}
    for path in files:
        fm, body = parse_frontmatter(path)
        rel = path.relative_to(ROOT)
        if not fm:
            errors.append(f'{rel}: missing frontmatter')
            continue
        for key in REQUIRED:
            if not fm.get(key):
                errors.append(f'{rel}: missing {key}')
        if fm.get('status') not in VALID_STATUS:
            errors.append(f'{rel}: invalid status {fm.get("status")}')
        title = fm.get('title')
        if title in titles:
            warnings.append(f'duplicate title: {title} ({titles[title]}, {rel})')
        titles[title] = rel
        if '<span style=' in body or '</span>' in body:
            errors.append(f'{rel}: contains Feishu span style')
        if 'images/《姚金刚提示词合集》' in body or 'files/《姚金刚提示词合集》' in body:
            warnings.append(f'{rel}: contains original attachment reference')

    print(f'Checked {len(files)} prompt files.')
    if warnings:
        print('\nWarnings:')
        for item in warnings:
            print(f'- {item}')
    if errors:
        print('\nErrors:')
        for item in errors:
            print(f'- {item}')
        sys.exit(1)
    print('OK')


if __name__ == '__main__':
    main()
