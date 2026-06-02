<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/Dependencies-Zero-success.svg" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Tests-61%20Passed-brightgreen.svg" alt="Tests">
</p>

<p align="center">
  <a href="#-简体中文">简体中文</a> · <a href="#-繁體中文">繁體中文</a> · <a href="#-english">English</a>
</p>

---

# 🦐 TokenSlim

> **轻量级 LLM Token 智能压缩引擎** — 零依赖纯 Python 实现，智能压缩 LLM 输入文本，减少 60-95% 的 Token 消耗，同时保留语义完整性。

---

## 🎉 项目介绍

**TokenSlim** 是一款专为 AI 开发者打造的轻量级 Token 压缩引擎。在使用大语言模型（LLM）时，输入文本的 Token 数量直接决定了 API 调用成本和响应速度。TokenSlim 通过多种智能压缩策略，在**不损失语义信息**的前提下，大幅减少 Token 消耗。

### 💡 解决的痛点

- 📉 **API 成本高昂**：每次 LLM 调用的 Token 费用累积可观，尤其是处理长文本、日志、代码时
- 🐌 **响应速度慢**：输入 Token 越多，模型推理时间越长
- 📦 **上下文窗口受限**：长文档、大量日志容易超出上下文长度限制
- 🔄 **RAG 检索块冗余**：检索到的文本块包含大量无关填充内容

### 🌟 自研差异化亮点

- 🇨🇳 **多语言深度优化**：针对中文、日文、韩文的 Token 特性做特殊处理，而非仅支持英文
- 🧩 **4 种压缩策略可组合**：空白压缩、语义压缩、结构压缩、多语言优化，灵活搭配
- 📊 **内置压缩质量评估**：实时反馈压缩率、语义保留度、结构保留度等关键指标
- 🔍 **自动内容类型检测**：智能识别 JSON / 代码 / 日志 / Markdown / 纯文本，自动匹配最优策略
- 🚫 **零外部依赖**：纯 Python 标准库实现，无任何第三方包依赖，安装即用

### 🔮 灵感来源

受 GitHub Trending 上 LLM Token 压缩工具的启发，我们独立设计并实现了 TokenSlim，在核心压缩算法上做了完全不同的技术选型，并增加了多语言支持和结构化数据优化。

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🧹 **空白压缩** | 移除多余空行、连续空格、冗余缩进，保留文本结构 |
| 🧠 **语义压缩** | 60+ 冗余短语映射，智能去除填充词和过度表达 |
| 🏗️ **结构压缩** | 自动识别 JSON / 代码 / 日志 / Markdown 并优化格式 |
| 🌏 **多语言优化** | 中文标点合并、日文助词优化、韩文语尾压缩 |
| 📊 **质量评估** | 压缩率、Token 节省估算、语义保留度、结构保留度 |
| ⚡ **自动检测** | 智能识别输入内容类型，自动选择最优策略组合 |
| 🎯 **零依赖** | 纯 Python 标准库，无任何第三方依赖 |
| 📦 **批量处理** | 支持单文本、文件、批量文本压缩 |

---

## 🚀 快速开始

### 环境要求

- **Python** >= 3.8（无需安装任何第三方依赖）

### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/TokenSlim.git
cd TokenSlim

# 安装（开发模式）
pip install -e .
```

### Python API 使用

```python
from tokenslim import TokenSlim

# 创建压缩器实例
compressor = TokenSlim()

# 压缩文本（自动策略）
original = """
In order to fully understand the concept, it is important to note that
the following information is provided for the purpose of explaining
the details in a comprehensive manner.
"""
compressed = compressor.compress(original)
print(compressed)
# 输出: "To understand the concept, the following information explains the details comprehensively."

# 查看压缩统计
stats = compressor.get_stats(original, compressed)
print(f"压缩率: {stats['compression_ratio']:.1f}%")
print(f"预估Token节省: {stats['estimated_token_savings']}")
print(f"语义保留度: {stats['semantic_preservation_score']:.1f}%")

# 使用指定策略
compressed = compressor.compress(text, strategy="aggressive")

# 压缩文件
result = compressor.compress_file("input.txt")

# 批量压缩
results = compressor.batch_compress(["text1", "text2", "text3"])
```

### 命令行使用

```bash
# 压缩管道输入文本并显示统计
echo "Your long text here..." | tokenslim --stats

# 压缩文件
tokenslim -f input.txt -o output.txt

# 使用激进压缩策略
tokenslim -f input.txt -s aggressive --stats

# 仅预览压缩效果（不输出结果）
tokenslim -f input.txt --dry-run

# 查看版本
tokenslim -v
```

---

## 📖 详细使用指南

### 压缩策略说明

| 策略 | 说明 | 适用场景 |
|------|------|----------|
| `auto` | 自动检测内容类型，选择最优策略组合 | 通用场景（默认） |
| `whitespace` | 仅压缩空白字符和格式 | 保留原始措辞，仅优化格式 |
| `semantic` | 去除冗余表达和填充词 | 自然语言文本、文档 |
| `structural` | 优化结构化数据格式 | JSON、代码、日志、Markdown |
| `aggressive` | 所有策略组合，最大压缩率 | 对压缩率要求极高的场景 |

### 典型使用场景

#### 1. 压缩 RAG 检索块

```python
from tokenslim import TokenSlim

compressor = TokenSlim(strategy="semantic")

# 压缩检索到的文档块，减少Token消耗
rag_chunks = ["chunk1...", "chunk2...", "chunk3..."]
compressed = compressor.batch_compress(rag_chunks)
```

#### 2. 压缩日志输入

```python
from tokenslim import TokenSlim

compressor = TokenSlim(strategy="structural")

# 自动检测日志格式并优化
log_text = open("app.log").read()
compressed = compressor.compress(log_text)
```

#### 3. 压缩 JSON 数据

```python
from tokenslim import TokenSlim

import json

compressor = TokenSlim(strategy="structural")

json_str = json.dumps(large_data, indent=2)
compressed = compressor.compress(json_str)
```

### 配置自定义

```python
from tokenslim import TokenSlim
from tokenslim.config import DEFAULT_CONFIG

# 自定义配置
config = DEFAULT_CONFIG.copy()
config["strategies"]["semantic"]["enabled"] = True
config["strategies"]["whitespace"]["max_consecutive_newlines"] = 2

compressor = TokenSlim(config=config)
```

---

## 💡 设计思路与迭代规划

### 设计理念

TokenSlim 遵循 **"最小信息损失，最大 Token 节省"** 的设计原则。每种压缩策略都经过精心设计，确保在压缩 Token 数量的同时，最大程度保留原始文本的语义信息和结构完整性。

### 技术选型

- **纯 Python 标准库**：选择零依赖方案，降低安装门槛，确保在任何 Python 环境中都能即装即用
- **策略模式架构**：采用可插拔的策略设计，每种压缩策略独立实现，便于扩展和维护
- **自动内容检测**：基于启发式规则的内容类型识别，无需额外 NLP 模型

### 后续迭代计划

- [ ] 🔌 **LLM API 代理模式**：作为中间代理自动压缩请求，对调用方透明
- [ ] 📊 **Token 精确计算**：集成 tiktoken 等库，提供精确的 Token 计数（可选依赖）
- [ ] 🌐 **更多语言支持**：增加阿拉伯语、印地语等语言的优化规则
- [ ] 🔄 **流式压缩**：支持对大文件的流式处理，避免内存溢出
- [ ] 🧪 **语义验证**：通过 LLM 验证压缩前后语义一致性（可选功能）

---

## 📦 打包与部署指南

### 作为 Python 包安装

```bash
# 从源码安装
git clone https://github.com/gitstq/TokenSlim.git
cd TokenSlim
pip install -e .

# 或直接使用 pip（发布后）
pip install tokenslim
```

### 作为 CLI 工具使用

安装后 `tokenslim` 命令自动注册到系统 PATH：

```bash
tokenslim --help
tokenslim -f yourfile.txt -s aggressive --stats
```

### 兼容环境

| 环境 | 支持情况 |
|------|----------|
| Python 3.8+ | ✅ 完全支持 |
| Windows / macOS / Linux | ✅ 跨平台 |
| 虚拟环境 (venv/conda) | ✅ 支持 |
| Docker | ✅ 支持 |

---

## 🤝 贡献指南

我们欢迎任何形式的贡献！无论是提交 Bug、改进文档，还是添加新的压缩策略。

### 提交 PR 规范

1. Fork 本仓库
2. 创建特性分支：`git checkout -b feat/your-feature`
3. 提交代码：`git commit -m "feat: add your feature"`
4. 推送分支：`git push origin feat/your-feature`
5. 提交 Pull Request

### 提交信息格式

遵循 Angular 提交规范：

- `feat:` 新增功能
- `fix:` 修复问题
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建/工具链更新

### Issue 反馈

请通过 [GitHub Issues](https://github.com/gitstq/TokenSlim/issues) 提交问题，包含复现步骤和预期行为。

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

---

<p align="center">
  Made with 🦐 by <a href="https://github.com/gitstq">gitstq</a>
</p>

---

# 🦐 TokenSlim

> **輕量級 LLM Token 智慧壓縮引擎** — 零依賴純 Python 實現，智慧壓縮 LLM 輸入文本，減少 60-95% 的 Token 消耗，同時保留語義完整性。

---

## 🎉 專案介紹

**TokenSlim** 是一款專為 AI 開發者打造的輕量級 Token 壓縮引擎。在使用大語言模型（LLM）時，輸入文本的 Token 數量直接決定了 API 呼叫成本和回應速度。TokenSlim 透過多種智慧壓縮策略，在**不損失語義資訊**的前提下，大幅減少 Token 消耗。

### 💡 解決的痛點

- 📉 **API 成本高昂**：每次 LLM 呼叫的 Token 費用累積可觀，尤其是處理長文本、日誌、程式碼時
- 🐌 **回應速度慢**：輸入 Token 越多，模型推理時間越長
- 📦 **上下文視窗受限**：長文件、大量日誌容易超出上下文長度限制
- 🔄 **RAG 檢索塊冗餘**：檢索到的文本塊包含大量無關填充內容

### 🌟 自研差異化亮點

- 🇨🇳 **多語言深度優化**：針對中文、日文、韓文的 Token 特性做特殊處理，而非僅支援英文
- 🧩 **4 種壓縮策略可組合**：空白壓縮、語義壓縮、結構壓縮、多語言優化，靈活搭配
- 📊 **內建壓縮品質評估**：即時回饋壓縮率、語義保留度、結構保留度等關鍵指標
- 🔍 **自動內容類型偵測**：智慧識別 JSON / 程式碼 / 日誌 / Markdown / 純文本，自動匹配最優策略
- 🚫 **零外部依賴**：純 Python 標準函式庫實現，無任何第三方套件依賴，安裝即用

### 🔮 靈感來源

受 GitHub Trending 上 LLM Token 壓縮工具的啟發，我們獨立設計並實現了 TokenSlim，在核心壓縮演算法上做了完全不同的技術選型，並增加了多語言支援和結構化資料優化。

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🧹 **空白壓縮** | 移除多餘空行、連續空格、冗餘縮排，保留文本結構 |
| 🧠 **語義壓縮** | 60+ 冗餘片語映射，智慧去除填充詞和過度表達 |
| 🏗️ **結構壓縮** | 自動識別 JSON / 程式碼 / 日誌 / Markdown 並優化格式 |
| 🌏 **多語言優化** | 中文標點合併、日文助詞優化、韓文語尾壓縮 |
| 📊 **品質評估** | 壓縮率、Token 節省估算、語義保留度、結構保留度 |
| ⚡ **自動偵測** | 智慧識別輸入內容類型，自動選擇最優策略組合 |
| 🎯 **零依賴** | 純 Python 標準函式庫，無任何第三方依賴 |
| 📦 **批次處理** | 支援單文本、檔案、批次文本壓縮 |

---

## 🚀 快速開始

### 環境要求

- **Python** >= 3.8（無需安裝任何第三方依賴）

### 安裝

```bash
# 克隆倉庫
git clone https://github.com/gitstq/TokenSlim.git
cd TokenSlim

# 安裝（開發模式）
pip install -e .
```

### Python API 使用

```python
from tokenslim import TokenSlim

# 建立壓縮器實例
compressor = TokenSlim()

# 壓縮文本（自動策略）
original = """
In order to fully understand the concept, it is important to note that
the following information is provided for the purpose of explaining
the details in a comprehensive manner.
"""
compressed = compressor.compress(original)
print(compressed)
# 輸出: "To understand the concept, the following information explains the details comprehensively."

# 查看壓縮統計
stats = compressor.get_stats(original, compressed)
print(f"壓縮率: {stats['compression_ratio']:.1f}%")
print(f"預估Token節省: {stats['estimated_token_savings']}")
print(f"語義保留度: {stats['semantic_preservation_score']:.1f}%")

# 使用指定策略
compressed = compressor.compress(text, strategy="aggressive")

# 壓縮檔案
result = compressor.compress_file("input.txt")

# 批次壓縮
results = compressor.batch_compress(["text1", "text2", "text3"])
```

### 命令列使用

```bash
# 壓縮管道輸入文本並顯示統計
echo "Your long text here..." | tokenslim --stats

# 壓縮檔案
tokenslim -f input.txt -o output.txt

# 使用激進壓縮策略
tokenslim -f input.txt -s aggressive --stats

# 僅預覽壓縮效果（不輸出結果）
tokenslim -f input.txt --dry-run

# 查看版本
tokenslim -v
```

---

## 📖 詳細使用指南

### 壓縮策略說明

| 策略 | 說明 | 適用場景 |
|------|------|----------|
| `auto` | 自動偵測內容類型，選擇最優策略組合 | 通用場景（預設） |
| `whitespace` | 僅壓縮空白字元和格式 | 保留原始措辭，僅優化格式 |
| `semantic` | 去除冗餘表達和填充詞 | 自然語言文本、文件 |
| `structural` | 優化結構化資料格式 | JSON、程式碼、日誌、Markdown |
| `aggressive` | 所有策略組合，最大壓縮率 | 對壓縮率要求極高的場景 |

### 典型使用場景

#### 1. 壓縮 RAG 檢索塊

```python
from tokenslim import TokenSlim

compressor = TokenSlim(strategy="semantic")

# 壓縮檢索到的文件塊，減少Token消耗
rag_chunks = ["chunk1...", "chunk2...", "chunk3..."]
compressed = compressor.batch_compress(rag_chunks)
```

#### 2. 壓縮日誌輸入

```python
from tokenslim import TokenSlim

compressor = TokenSlim(strategy="structural")

# 自動偵測日誌格式並優化
log_text = open("app.log").read()
compressed = compressor.compress(log_text)
```

#### 3. 壓縮 JSON 資料

```python
from tokenslim import TokenSlim

import json

compressor = TokenSlim(strategy="structural")

json_str = json.dumps(large_data, indent=2)
compressed = compressor.compress(json_str)
```

---

## 💡 設計思路與迭代規劃

### 設計理念

TokenSlim 遵循 **「最小資訊損失，最大 Token 節省」** 的設計原則。每種壓縮策略都經過精心設計，確保在壓縮 Token 數量的同時，最大程度保留原始文本的語義資訊和結構完整性。

### 技術選型

- **純 Python 標準函式庫**：選擇零依賴方案，降低安裝門檻，確保在任何 Python 環境中都能即裝即用
- **策略模式架構**：採用可插拔的策略設計，每種壓縮策略獨立實現，便於擴展和維護
- **自動內容偵測**：基於啟發式規則的內容類型識別，無需額外 NLP 模型

### 後續迭代計劃

- [ ] 🔌 **LLM API 代理模式**：作為中間代理自動壓縮請求，對呼叫方透明
- [ ] 📊 **Token 精確計算**：整合 tiktoken 等函式庫，提供精確的 Token 計數（可選依賴）
- [ ] 🌐 **更多語言支援**：增加阿拉伯語、印地語等語言的優化規則
- [ ] 🔄 **串流壓縮**：支援對大檔案的串流處理，避免記憶體溢出
- [ ] 🧪 **語義驗證**：透過 LLM 驗證壓縮前後語義一致性（可選功能）

---

## 📦 打包與部署指南

### 作為 Python 套件安裝

```bash
# 從原始碼安裝
git clone https://github.com/gitstq/TokenSlim.git
cd TokenSlim
pip install -e .

# 或直接使用 pip（發布後）
pip install tokenslim
```

### 作為 CLI 工具使用

安裝後 `tokenslim` 命令自動註冊到系統 PATH：

```bash
tokenslim --help
tokenslim -f yourfile.txt -s aggressive --stats
```

### 相容環境

| 環境 | 支援情況 |
|------|----------|
| Python 3.8+ | ✅ 完全支援 |
| Windows / macOS / Linux | ✅ 跨平台 |
| 虛擬環境 (venv/conda) | ✅ 支援 |
| Docker | ✅ 支援 |

---

## 🤝 貢獻指南

我們歡迎任何形式的貢獻！無論是提交 Bug、改進文件，還是新增新的壓縮策略。

### 提交 PR 規範

1. Fork 本倉庫
2. 建立特性分支：`git checkout -b feat/your-feature`
3. 提交程式碼：`git commit -m "feat: add your feature"`
4. 推送分支：`git push origin feat/your-feature`
5. 提交 Pull Request

### 提交資訊格式

遵循 Angular 提交規範：

- `feat:` 新增功能
- `fix:` 修復問題
- `docs:` 文件更新
- `refactor:` 程式碼重構
- `test:` 測試相關
- `chore:` 建構/工具鏈更新

### Issue 回饋

請透過 [GitHub Issues](https://github.com/gitstq/TokenSlim/issues) 提交問題，包含重現步驟和預期行為。

---

## 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

<p align="center">
  Made with 🦐 by <a href="https://github.com/gitstq">gitstq</a>
</p>

---

# 🦐 TokenSlim

> **Lightweight LLM Token Intelligent Compression Engine** — Zero-dependency pure Python implementation that intelligently compresses LLM input text, reducing token consumption by 60-95% while preserving semantic integrity.

---

## 🎉 Introduction

**TokenSlim** is a lightweight token compression engine designed specifically for AI developers. When working with Large Language Models (LLMs), the token count of input text directly determines API costs and response speed. TokenSlim applies multiple intelligent compression strategies to significantly reduce token consumption **without losing semantic information**.

### 💡 Problems Solved

- 📉 **High API Costs**: Token charges accumulate quickly, especially when processing long texts, logs, and code
- 🐌 **Slow Response Times**: More input tokens means longer model inference times
- 📦 **Limited Context Windows**: Long documents and extensive logs easily exceed context length limits
- 🔄 **Redundant RAG Chunks**: Retrieved text chunks often contain irrelevant filler content

### 🌟 Differentiation Highlights

- 🇨🇳 **Deep Multilingual Optimization**: Special token handling for Chinese, Japanese, and Korean — not just English
- 🧩 **4 Composable Compression Strategies**: Whitespace, semantic, structural, and multilingual — mix and match freely
- 📊 **Built-in Quality Assessment**: Real-time feedback on compression ratio, semantic preservation, and structural integrity
- 🔍 **Auto Content Type Detection**: Intelligently identifies JSON / code / logs / Markdown / plain text and selects optimal strategies
- 🚫 **Zero Dependencies**: Pure Python standard library — no third-party packages, install and run instantly

### 🔮 Inspiration

Inspired by LLM token compression tools trending on GitHub, we independently designed and built TokenSlim with a completely different technical approach to core compression algorithms, plus added multilingual support and structured data optimization.

---

## ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🧹 **Whitespace Compression** | Removes excessive blank lines, consecutive spaces, and redundant indentation while preserving structure |
| 🧠 **Semantic Compression** | 60+ redundant phrase mappings that intelligently remove filler words and over-expression |
| 🏗️ **Structural Compression** | Auto-detects and optimizes JSON / code / logs / Markdown formats |
| 🌏 **Multilingual Optimization** | Chinese punctuation merging, Japanese particle optimization, Korean ending compression |
| 📊 **Quality Assessment** | Compression ratio, estimated token savings, semantic preservation, structural integrity scores |
| ⚡ **Auto Detection** | Intelligently identifies input content type and selects the optimal strategy combination |
| 🎯 **Zero Dependencies** | Pure Python standard library, no third-party dependencies whatsoever |
| 📦 **Batch Processing** | Supports single text, file, and batch text compression |

---

## 🚀 Quick Start

### Requirements

- **Python** >= 3.8 (no third-party dependencies required)

### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/TokenSlim.git
cd TokenSlim

# Install (development mode)
pip install -e .
```

### Python API Usage

```python
from tokenslim import TokenSlim

# Create a compressor instance
compressor = TokenSlim()

# Compress text (auto strategy)
original = """
In order to fully understand the concept, it is important to note that
the following information is provided for the purpose of explaining
the details in a comprehensive manner.
"""
compressed = compressor.compress(original)
print(compressed)
# Output: "To understand the concept, the following information explains the details comprehensively."

# View compression statistics
stats = compressor.get_stats(original, compressed)
print(f"Compression ratio: {stats['compression_ratio']:.1f}%")
print(f"Estimated token savings: {stats['estimated_token_savings']}")
print(f"Semantic preservation: {stats['semantic_preservation_score']:.1f}%")

# Use a specific strategy
compressed = compressor.compress(text, strategy="aggressive")

# Compress a file
result = compressor.compress_file("input.txt")

# Batch compression
results = compressor.batch_compress(["text1", "text2", "text3"])
```

### Command Line Usage

```bash
# Compress piped text with statistics
echo "Your long text here..." | tokenslim --stats

# Compress a file
tokenslim -f input.txt -o output.txt

# Use aggressive compression
tokenslim -f input.txt -s aggressive --stats

# Preview only (no output)
tokenslim -f input.txt --dry-run

# Check version
tokenslim -v
```

---

## 📖 Detailed Usage Guide

### Compression Strategies

| Strategy | Description | Best For |
|----------|-------------|----------|
| `auto` | Auto-detects content type, selects optimal strategy combination | General use (default) |
| `whitespace` | Compresses only whitespace and formatting | Preserve original wording, optimize format |
| `semantic` | Removes redundant expressions and filler words | Natural language text, documents |
| `structural` | Optimizes structured data formats | JSON, code, logs, Markdown |
| `aggressive` | All strategies combined for maximum compression | Maximum compression ratio required |

### Typical Use Cases

#### 1. Compress RAG Retrieved Chunks

```python
from tokenslim import TokenSlim

compressor = TokenSlim(strategy="semantic")

# Compress retrieved document chunks to reduce token consumption
rag_chunks = ["chunk1...", "chunk2...", "chunk3..."]
compressed = compressor.batch_compress(rag_chunks)
```

#### 2. Compress Log Input

```python
from tokenslim import TokenSlim

compressor = TokenSlim(strategy="structural")

# Auto-detect log format and optimize
log_text = open("app.log").read()
compressed = compressor.compress(log_text)
```

#### 3. Compress JSON Data

```python
from tokenslim import TokenSlim

import json

compressor = TokenSlim(strategy="structural")

json_str = json.dumps(large_data, indent=2)
compressed = compressor.compress(json_str)
```

---

## 💡 Design Philosophy & Roadmap

### Design Philosophy

TokenSlim follows the principle of **"Minimum Information Loss, Maximum Token Savings."** Each compression strategy is carefully designed to maximize token reduction while preserving the semantic information and structural integrity of the original text.

### Technical Choices

- **Pure Python Standard Library**: Zero-dependency approach lowers the installation barrier and ensures it works in any Python environment out of the box
- **Strategy Pattern Architecture**: Pluggable strategy design where each compression strategy is independently implemented for easy extension and maintenance
- **Auto Content Detection**: Heuristic rule-based content type identification — no additional NLP models needed

### Roadmap

- [ ] 🔌 **LLM API Proxy Mode**: Transparently compress requests as a middleware proxy
- [ ] 📊 **Precise Token Counting**: Integrate tiktoken for accurate token counting (optional dependency)
- [ ] 🌐 **More Language Support**: Add optimization rules for Arabic, Hindi, and more
- [ ] 🔄 **Streaming Compression**: Stream processing for large files to avoid memory overflow
- [ ] 🧪 **Semantic Validation**: LLM-based verification of semantic consistency before and after compression (optional)

---

## 📦 Packaging & Deployment

### Install as Python Package

```bash
# Install from source
git clone https://github.com/gitstq/TokenSlim.git
cd TokenSlim
pip install -e .

# Or via pip (after publishing)
pip install tokenslim
```

### Use as CLI Tool

After installation, the `tokenslim` command is automatically registered to your system PATH:

```bash
tokenslim --help
tokenslim -f yourfile.txt -s aggressive --stats
```

### Compatible Environments

| Environment | Support |
|-------------|---------|
| Python 3.8+ | ✅ Full support |
| Windows / macOS / Linux | ✅ Cross-platform |
| Virtual environments (venv/conda) | ✅ Supported |
| Docker | ✅ Supported |

---

## 🤝 Contributing

We welcome contributions of all kinds! Whether it's bug reports, documentation improvements, or new compression strategies.

### PR Submission Guidelines

1. Fork this repository
2. Create a feature branch: `git checkout -b feat/your-feature`
3. Commit your changes: `git commit -m "feat: add your feature"`
4. Push the branch: `git push origin feat/your-feature`
5. Submit a Pull Request

### Commit Message Format

Follow the Angular commit convention:

- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation updates
- `refactor:` Code refactoring
- `test:` Test-related changes
- `chore:` Build/toolchain updates

### Issue Reporting

Please submit issues via [GitHub Issues](https://github.com/gitstq/TokenSlim/issues) with reproduction steps and expected behavior.

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<p align="center">
  Made with 🦐 by <a href="https://github.com/gitstq">gitstq</a>
</p>
