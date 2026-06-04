"""Shared configuration for catalog and webpage generation scripts."""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROMPTS_DIR = ROOT / "prompts"

CATEGORY_ORDER = [
    "AI方法",
    "AI工作",
    "AI学习",
    "AI生活",
    "AI教育",
    "AI内容",
    "AI编程",
    "AI营销",
    "AI思考",
]

CATEGORY_DESCRIPTIONS = {
    "AI方法": "元提示词、反编译、网页逆向、提示词工程框架",
    "AI工作": "企业调研、合同、客服、销售、产品原型、PPT、网页",
    "AI学习": "学习方法、记忆术、费曼提问、习惯养成",
    "AI生活": "健康、亲子、生活创作",
    "AI教育": "儿童教育、互动学习页面、小游戏生成、教学活动",
    "AI内容": "写作、润色、标题、公众号HTML、视频、图像、PPT创意",
    "AI编程": "架构设计、系统方案、开发协作",
    "AI营销": "GEO内容生成、Schema.org结构化数据、AI搜索优化",
    "AI思考": "批判思维、记忆宫殿、标题灵感、思维工具",
}


def detect_repo_url() -> str:
    """Detect the GitHub repository URL from git remote origin."""
    default = "https://github.com/yaojingang/yao-open-prompts"
    try:
        raw = subprocess.check_output(
            ["git", "remote", "get-url", "origin"],
            cwd=ROOT,
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        # Normalize various remote URL formats to HTTPS browse URL
        for prefix in ("https://", "http://"):
            if raw.startswith(prefix):
                url = raw.removeprefix(prefix)
                # Strip proxy prefixes (e.g. git-manager.devin.ai/proxy/)
                if "/proxy/" in url:
                    url = url.split("/proxy/", 1)[1]
                url = url.removesuffix(".git")
                return f"https://{url}"
        if raw.startswith("git@"):
            # git@github.com:owner/repo.git
            host_path = raw.removeprefix("git@").removesuffix(".git")
            host, path = host_path.split(":", 1)
            return f"https://{host}/{path}"
    except (subprocess.CalledProcessError, FileNotFoundError, ValueError):
        pass
    return default
