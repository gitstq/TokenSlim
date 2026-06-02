# TokenSlim

轻量级LLM Token智能压缩引擎

纯Python实现，零外部依赖，对LLM输入文本进行智能压缩，减少60-95%的token数量，同时保留语义完整性。

## 安装

```bash
pip install -e .
```

## 快速开始

```python
from tokenslim import TokenSlim

compressor = TokenSlim()
result = compressor.compress("your text here")
stats = compressor.get_stats("your text here", result)
```

## 命令行使用

```bash
# 压缩文本
echo "your text" | tokenslim --stats

# 压缩文件
tokenslim -f input.txt -o output.txt -s aggressive

# 查看帮助
tokenslim --help
```

## 压缩策略

- `auto` - 自动检测文本类型并选择最优策略组合（默认）
- `whitespace` - 纯空白压缩
- `semantic` - 语义压缩
- `structural` - 结构压缩
- `aggressive` - 激进压缩（所有策略组合）

## License

MIT
