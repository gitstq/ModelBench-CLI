<!-- Language Switcher -->
<p align="center">
  <a href="#简体中文">简体中文</a> |
  <a href="#繁體中文">繁體中文</a> |
  <a href="#english">English</a>
</p>

---

<a name="简体中文"></a>
## 🎉 项目介绍

**ModelBench-CLI** 是一款**轻量级终端AI模型性能基准测试与对比引擎**，帮助开发者快速评估和对比不同AI模型的性能表现，让模型选型有据可依。

### 解决的用户痛点
- 🤔 **模型选型困难**：面对众多AI模型，不知道哪个最适合你的场景？
- 📊 **性能数据缺失**：官方数据不够直观，需要真实环境测试数据？
- 💰 **成本难以预估**：不同模型定价复杂，难以估算实际调用成本？
- ⚡ **性能差异不明**：延迟、吞吐量等关键指标缺乏直观对比？

### 自研差异化亮点
- 🚀 **零外部依赖**：纯Python标准库实现，无需安装任何第三方包，开箱即用
- 📊 **多维度评估**：延迟、吞吐量、成本、成功率全方位对比分析
- 🎨 **TUI可视化**：终端界面实时显示测试进度和结果，支持ASCII图表
- 📝 **多格式报告**：支持JSON、CSV、Markdown、HTML多种输出格式
- 🔧 **灵活配置**：支持自定义测试场景、模型配置和Provider扩展
- 🏎️ **压力测试**：内置StressTestRunner，支持 sustained load testing

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🏎️ **延迟测试** | 测量TTFT（首字延迟）和总响应时间，支持P50/P95/P99统计 |
| 📈 **吞吐量分析** | 计算tokens/second实时生成速度 |
| 💰 **成本计算** | 自动计算并对比不同模型的API调用成本 |
| 📊 **统计分析** | 均值、中位数、标准差、百分位数等完整统计指标 |
| 🔄 **并行测试** | 支持多模型并行基准测试，提升测试效率 |
| 📋 **预设模型** | 内置OpenAI、Anthropic、Google、Azure、AWS、Ollama等主流模型配置 |
| 🖥️ **TUI仪表板** | 实时终端仪表板，进度条、统计面板、日志输出 |
| 📄 **报告导出** | JSON/CSV/Markdown/HTML多格式报告一键生成 |

---

## 🚀 快速开始

### 环境要求
- **Python 3.8+**
- **零外部依赖**（纯标准库实现）

### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/ModelBench-CLI.git
cd ModelBench-CLI

# 安装
pip install -e .
```

### 基本使用

```bash
# 列出所有可用模型
modelbench list models

# 列出所有提供商
modelbench list providers

# 运行基准测试（指定模型）
modelbench run -m openai/gpt-4o-mini -r 3 -w 1

# 对比多个模型
modelbench compare -m openai/gpt-4o-mini,anthropic/claude-3-haiku

# 对比所有模型
modelbench compare --all

# 生成HTML报告
modelbench report -i results.json -f html -o report.html

# 查看配置
modelbench config show
```

---

## 📖 详细使用指南

### 命令详解

#### 1. 运行基准测试

```bash
# 测试指定模型
modelbench run -m openai/gpt-4o,anthropic/claude-4-sonnet

# 按提供商筛选
modelbench run -p openai

# 自定义测试参数
modelbench run -m openai/gpt-4o -r 10 -w 3  # 10次测试，3次预热

# 并行测试
modelbench run --all --parallel

# 导出结果
modelbench run -m openai/gpt-4o -o results.json -f json
```

#### 2. 模型对比

```bash
# 对比所有模型
modelbench compare --all

# 对比指定模型
modelbench compare -m openai/gpt-4o,anthropic/claude-4-sonnet
```

#### 3. 列出信息

```bash
# 列出提供商
modelbench list providers

# 列出模型
modelbench list models

# 按提供商筛选
modelbench list models -p openai

# 列出能力
modelbench list capabilities
```

#### 4. 配置管理

```bash
# 查看配置
modelbench config show

# 设置API密钥
modelbench config set openai.api_key YOUR_KEY

# 初始化配置文件
modelbench config init
```

### 配置API密钥

```bash
# 方式1：环境变量（推荐）
export OPENAI_API_KEY="your-key"
export ANTHROPIC_API_KEY="your-key"
export GOOGLE_API_KEY="your-key"

# 方式2：配置命令
modelbench config set openai.api_key YOUR_KEY
```

### 输出格式

| 格式 | 说明 | 适用场景 |
|------|------|----------|
| `json` | 机器可读 | 自动化处理、数据存储 |
| `csv` | 表格格式 | Excel分析、数据可视化 |
| `markdown` | 文档格式 | 项目文档、GitHub展示 |
| `html` | 网页格式 | 可视化展示、分享报告 |

---

## 💡 设计思路与迭代规划

### 设计理念
- **轻量优先**：零外部依赖，开箱即用，单文件可运行
- **开发者友好**：清晰的CLI界面，丰富的输出格式，详细的错误提示
- **可扩展性**：模块化设计，易于添加新模型和Provider

### 技术选型
- **纯Python标准库**：确保最大兼容性，无需网络安装依赖
- **dataclass**：简洁的数据结构定义
- **ThreadPoolExecutor**：并行测试支持
- **ANSI转义码**：终端颜色与TUI效果

### 后续迭代计划
- [ ] 支持真实API调用测试（当前为模拟模式）
- [ ] 添加更多AI提供商（Cohere、Mistral、DeepSeek等）
- [ ] 支持自定义测试脚本和Prompt模板
- [ ] Web Dashboard界面（基于内置HTTP服务器）
- [ ] 历史数据对比分析与趋势图
- [ ] 支持流式输出测试

---

## 📦 打包与部署指南

### 本地安装

```bash
# 开发模式安装
pip install -e .

# 完整安装（含开发工具）
pip install -e ".[dev]"
```

### 打包发布

```bash
# 构建分发包
python -m build

# 上传到PyPI
twine upload dist/*
```

### 单文件运行

由于项目零依赖，你可以直接复制 `modelbench/` 目录到任何Python 3.8+环境运行：

```bash
python -m modelbench.cli --help
```

---

## 🤝 贡献指南

我们欢迎所有形式的贡献！

### 提交PR
1. Fork本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'feat: Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建Pull Request

### Issue反馈
- 使用GitHub Issues报告问题
- 请提供详细的复现步骤和环境信息

---

## 📄 开源协议说明

本项目采用 **MIT License** 开源协议。

```
MIT License

Copyright (c) 2025 ModelBench Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<a name="繁體中文"></a>
## 🎉 專案介紹

**ModelBench-CLI** 是一款**輕量級終端AI模型效能基準測試與對比引擎**，幫助開發者快速評估和對比不同AI模型的效能表現，讓模型選型有據可依。

### 解決的使用者痛點
- 🤔 **模型選型困難**：面對眾多AI模型，不知道哪個最適合你的場景？
- 📊 **效能資料缺失**：官方資料不夠直觀，需要真實環境測試資料？
- 💰 **成本難以預估**：不同模型定價複雜，難以估算實際呼叫成本？
- ⚡ **效能差異不明**：延遲、吞吐量等關鍵指標缺乏直觀對比？

### 自研差異化亮點
- 🚀 **零外部依賴**：純Python標準庫實現，無需安裝任何第三方套件，開箱即用
- 📊 **多維度評估**：延遲、吞吐量、成本、成功率全方位對比分析
- 🎨 **TUI視覺化**：終端介面即時顯示測試進度和結果，支援ASCII圖表
- 📝 **多格式報告**：支援JSON、CSV、Markdown、HTML多種輸出格式
- 🔧 **靈活配置**：支援自訂測試場景、模型配置和Provider擴展
- 🏎️ **壓力測試**：內建StressTestRunner，支援 sustained load testing

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🏎️ **延遲測試** | 測量TTFT（首字延遲）和總回應時間，支援P50/P95/P99統計 |
| 📈 **吞吐量分析** | 計算tokens/second即時生成速度 |
| 💰 **成本計算** | 自動計算並對比不同模型的API呼叫成本 |
| 📊 **統計分析** | 平均值、中位數、標準差、百分位數等完整統計指標 |
| 🔄 **並行測試** | 支援多模型並行基準測試，提升測試效率 |
| 📋 **預設模型** | 內建OpenAI、Anthropic、Google、Azure、AWS、Ollama等主流模型配置 |
| 🖥️ **TUI儀表板** | 即時終端儀表板，進度條、統計面板、日誌輸出 |
| 📄 **報告匯出** | JSON/CSV/Markdown/HTML多格式報告一鍵生成 |

---

## 🚀 快速開始

### 環境要求
- **Python 3.8+**
- **零外部依賴**（純標準庫實現）

### 安裝

```bash
# 複製儲存庫
git clone https://github.com/gitstq/ModelBench-CLI.git
cd ModelBench-CLI

# 安裝
pip install -e .
```

### 基本使用

```bash
# 列出所有可用模型
modelbench list models

# 列出所有提供商
modelbench list providers

# 執行基準測試（指定模型）
modelbench run -m openai/gpt-4o-mini -r 3 -w 1

# 對比多個模型
modelbench compare -m openai/gpt-4o-mini,anthropic/claude-3-haiku

# 對比所有模型
modelbench compare --all

# 生成HTML報告
modelbench report -i results.json -f html -o report.html

# 查看配置
modelbench config show
```

---

## 📄 開源協議說明

本專案採用 **MIT License** 開源協議。

---

<a name="english"></a>
## 🎉 Introduction

**ModelBench-CLI** is a **lightweight terminal AI model performance benchmark and comparison engine** that helps developers quickly evaluate and compare the performance of different AI models, making model selection data-driven.

### Problems Solved
- 🤔 **Model Selection Difficulty**: Faced with numerous AI models, unsure which one fits your scenario?
- 📊 **Lack of Performance Data**: Official data not intuitive enough, need real-world testing data?
- 💰 **Hard to Estimate Costs**: Complex pricing across models makes actual cost estimation difficult?
- ⚡ **Unclear Performance Differences**: Lack of comparison on key metrics like latency and throughput?

### Key Differentiators
- 🚀 **Zero External Dependencies**: Pure Python standard library, no third-party packages required, works out of the box
- 📊 **Multi-dimensional Evaluation**: Comprehensive comparison of latency, throughput, cost, and success rate
- 🎨 **TUI Visualization**: Real-time progress and results display in terminal with ASCII charts
- 📝 **Multi-format Reports**: Support for JSON, CSV, Markdown, and HTML output formats
- 🔧 **Flexible Configuration**: Support for custom test scenarios, model configurations, and Provider extensions
- 🏎️ **Stress Testing**: Built-in StressTestRunner with sustained load testing support

---

## ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🏎️ **Latency Testing** | Measure TTFT (Time to First Token) and total response time with P50/P95/P99 statistics |
| 📈 **Throughput Analysis** | Calculate real-time tokens/second generation speed |
| 💰 **Cost Calculation** | Automatically calculate and compare API call costs across models |
| 📊 **Statistical Analysis** | Complete metrics including mean, median, standard deviation, percentiles |
| 🔄 **Parallel Testing** | Support for multi-model parallel benchmarking |
| 📋 **Preset Models** | Built-in configurations for OpenAI, Anthropic, Google, Azure, AWS, Ollama, and more |
| 🖥️ **TUI Dashboard** | Real-time terminal dashboard with progress bars, stats panels, and logs |
| 📄 **Report Export** | One-click generation of JSON/CSV/Markdown/HTML reports |

---

## 🚀 Quick Start

### Requirements
- **Python 3.8+**
- **No external dependencies** (pure standard library implementation)

### Installation

```bash
# Clone repository
git clone https://github.com/gitstq/ModelBench-CLI.git
cd ModelBench-CLI

# Install
pip install -e .
```

### Basic Usage

```bash
# List all available models
modelbench list models

# List all providers
modelbench list providers

# Run benchmark (specific model)
modelbench run -m openai/gpt-4o-mini -r 3 -w 1

# Compare multiple models
modelbench compare -m openai/gpt-4o-mini,anthropic/claude-3-haiku

# Compare all models
modelbench compare --all

# Generate HTML report
modelbench report -i results.json -f html -o report.html

# View configuration
modelbench config show
```

---

## 📖 Detailed Usage Guide

### Command Reference

#### 1. Run Benchmarks

```bash
# Test specific models
modelbench run -m openai/gpt-4o,anthropic/claude-4-sonnet

# Filter by provider
modelbench run -p openai

# Custom test parameters
modelbench run -m openai/gpt-4o -r 10 -w 3  # 10 runs, 3 warmup

# Parallel testing
modelbench run --all --parallel

# Export results
modelbench run -m openai/gpt-4o -o results.json -f json
```

#### 2. Compare Models

```bash
# Compare all models
modelbench compare --all

# Compare specific models
modelbench compare -m openai/gpt-4o,anthropic/claude-4-sonnet
```

#### 3. List Information

```bash
# List providers
modelbench list providers

# List models
modelbench list models

# Filter by provider
modelbench list models -p openai

# List capabilities
modelbench list capabilities
```

#### 4. Configuration Management

```bash
# View configuration
modelbench config show

# Set API key
modelbench config set openai.api_key YOUR_KEY

# Initialize config file
modelbench config init
```

### Configure API Keys

```bash
# Method 1: Environment variables (recommended)
export OPENAI_API_KEY="your-key"
export ANTHROPIC_API_KEY="your-key"
export GOOGLE_API_KEY="your-key"

# Method 2: Config command
modelbench config set openai.api_key YOUR_KEY
```

### Output Formats

| Format | Description | Use Case |
|--------|-------------|----------|
| `json` | Machine-readable | Automation, data storage |
| `csv` | Spreadsheet format | Excel analysis, data visualization |
| `markdown` | Documentation format | Project docs, GitHub display |
| `html` | Web format | Visualization, sharing reports |

---

## 💡 Design Philosophy & Roadmap

### Design Principles
- **Lightweight First**: Zero external dependencies, works out of the box, single-file runnable
- **Developer Friendly**: Clear CLI interface, rich output formats, detailed error messages
- **Extensibility**: Modular design, easy to add new models and Providers

### Tech Stack
- **Pure Python Standard Library**: Ensures maximum compatibility, no network installation required
- **dataclass**: Clean data structure definitions
- **ThreadPoolExecutor**: Parallel testing support
- **ANSI Escape Codes**: Terminal colors and TUI effects

### Roadmap
- [ ] Support for real API call testing (currently simulation mode)
- [ ] Add more AI providers (Cohere, Mistral, DeepSeek, etc.)
- [ ] Support custom test scripts and Prompt templates
- [ ] Web Dashboard interface (based on built-in HTTP server)
- [ ] Historical data comparison analysis and trend charts
- [ ] Support streaming output testing

---

## 📦 Packaging & Deployment

### Local Installation

```bash
# Development mode
pip install -e .

# Full installation (with dev tools)
pip install -e ".[dev]"
```

### Build & Publish

```bash
# Build distribution
python -m build

# Upload to PyPI
twine upload dist/*
```

### Single File Execution

Since the project has zero dependencies, you can directly copy the `modelbench/` directory to any Python 3.8+ environment:

```bash
python -m modelbench.cli --help
```

---

## 🤝 Contributing

We welcome all forms of contributions!

### Submit PR
1. Fork this repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'feat: Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Create Pull Request

### Report Issues
- Use GitHub Issues to report problems
- Please provide detailed reproduction steps and environment info

---

## 📄 License

This project is licensed under the **MIT License**.

```
MIT License

Copyright (c) 2025 ModelBench Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<p align="center">
  Made with ❤️ by ModelBench Team
</p>
