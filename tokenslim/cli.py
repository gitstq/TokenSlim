# -*- coding: utf-8 -*-
"""
TokenSlim 命令行入口

使用argparse实现CLI接口，支持多种压缩策略和统计输出。
"""

import argparse
import sys

from tokenslim import __version__
from tokenslim.core.compressor import TokenSlim
from tokenslim.utils import format_stats


def create_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        prog="tokenslim",
        description="TokenSlim - 轻量级LLM Token智能压缩引擎",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "示例:\n"
            "  echo 'text' | tokenslim --stats\n"
            "  tokenslim -f input.txt -o output.txt -s aggressive\n"
            "  tokenslim 'your text here' --dry-run\n"
        ),
    )

    parser.add_argument(
        "input",
        nargs="?",
        help="待压缩的文本（可选，也可通过 -f 指定文件或从stdin读取）",
    )

    parser.add_argument(
        "-s", "--strategy",
        choices=["auto", "whitespace", "semantic", "structural", "aggressive"],
        default="auto",
        help="压缩策略 (默认: auto)",
    )

    parser.add_argument(
        "-f", "--file",
        help="从文件读取输入",
    )

    parser.add_argument(
        "-o", "--output",
        help="输出到文件",
    )

    parser.add_argument(
        "--stats",
        action="store_true",
        help="显示压缩统计信息",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="仅显示统计信息，不输出压缩结果",
    )

    parser.add_argument(
        "--config",
        help="配置文件路径（JSON格式）",
    )

    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"tokenslim {__version__}",
    )

    return parser


def main(argv: list = None) -> int:
    """
    CLI主入口

    Args:
        argv: 命令行参数列表，None表示使用sys.argv

    Returns:
        退出码（0表示成功，1表示错误）
    """
    parser = create_parser()
    args = parser.parse_args(argv)

    # 确定输入来源
    text = None

    if args.file:
        # 从文件读取
        try:
            compressor = TokenSlim()
            text = compressor.compress_file(args.file, args.strategy)
            # 重新读取原始文本用于统计
            encodings = ["utf-8", "gbk", "gb2312", "latin-1"]
            for enc in encodings:
                try:
                    with open(args.file, "r", encoding=enc) as f:
                        original = f.read()
                    break
                except (UnicodeDecodeError, LookupError):
                    continue
            compressed = text
        except (FileNotFoundError, IOError) as e:
            print(f"错误: {e}", file=sys.stderr)
            return 1
    elif args.input:
        # 从命令行参数读取
        original = args.input
        compressor = TokenSlim()
        compressed = compressor.compress(original, args.strategy)
    else:
        # 从stdin读取
        if sys.stdin.isatty():
            parser.print_help()
            return 0
        original = sys.stdin.read()
        compressor = TokenSlim()
        compressed = compressor.compress(original, args.strategy)

    # 显示统计信息
    if args.stats or args.dry_run:
        stats = compressor.get_stats(original, compressed)
        print(format_stats(stats))

    # 输出压缩结果
    if not args.dry_run:
        if args.output:
            try:
                with open(args.output, "w", encoding="utf-8") as f:
                    f.write(compressed)
            except IOError as e:
                print(f"错误: 无法写入文件: {e}", file=sys.stderr)
                return 1
        else:
            print(compressed)

    return 0


if __name__ == "__main__":
    sys.exit(main())
