<!-- Language Switcher -->
<p align="center">
  <a href="#简体中文">简体中文</a> | 
  <a href="#繁體中文">繁體中文</a> | 
  <a href="#english">English</a>
</p>

---

<a name="简体中文"></a>
## 🎉 项目介绍

**ModelBench-CLI** 是一款**轻量级终端AI模型性能基准测试引擎**，帮助开发者快速评估和对比不同AI模型的性能表现。

### 解决的痛点
- 🤔 **模型选型困难**：面对众多AI模型，不知道哪个最适合你的场景？
- 📊 **性能数据缺失**：官方数据不够直观，需要真实环境测试？
- 💰 **成本难以预估**：不同模型定价复杂，难以估算实际成本？
- ⚡ **性能差异不明**：延迟、吞吐量等关键指标缺乏对比？

### 自研差异化亮点
- 🚀 **零外部依赖**：纯Python标准库实现，无需安装任何第三方包
- 📊 **多维度评估**：延迟、吞吐量、成本、成功率全方位对比
- 🎨 **TUI可视化**：终端界面实时显示测试进度和结果
- 📝 **多格式报告**：支持JSON、CSV、Markdown、HTML多种输出格式
- 🔧 **灵活配置**：支持自定义测试场景和模型配置

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🏎️ **延迟测试** | 测量TTFT（首字延迟）和总响应时间 |
| 📈 **吞吐量分析** | 计算tokens/second实时生成速度 |
| 💰 **成本计算** | 自动计算并对比不同模型的API调用成本 |
| 📊 **统计分析** | 均值、中位数、P95/P99等完整统计指标 |
| 🔄 **并行测试** | 支持多模型并行基准测试 |
| 📋 **预设模型** | 内置OpenAI、Anthropic、Google等主流模型配置 |

---

## 🚀 快速开始

### 环境要求
- Python 3.8+
- 无需外部依赖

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
# 运行基准测试
modelbench run -m openai/gpt-4o,anthropic/claude-4-sonnet

# 比较所有模型
modelbench compare --all

# 列出可用模型
modelbench list models

# 生成HTML报告
modelbench report -f html -o report.html
```

---

## 📖 详细使用指南

### 命令详解

#### 1. 运行基准测试

```bash
# 测试指定模型
modelbench run -m openai/gpt-4o,anthropic/claude-4-sonnet,google/gemini-2.5-pro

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
# 方式1：环境变量
export OPENAI_API_KEY="your-key"
export ANTHROPIC_API_KEY="your-key"
export GOOGLE_API_KEY="your-key"

# 方式2：配置命令
modelbench config set openai.api_key YOUR_KEY
```

### 输出格式

| 格式 | 说明 | 适用场景 |
|------|------|----------|
| `json` | 机器可读 | 自动化处理 |
| `csv` | 表格格式 | Excel分析 |
| `markdown` | 文档格式 | 项目文档 |
| `html` | 网页格式 | 可视化展示 |

---

## 💡 设计思路与迭代规划

### 设计理念
- **轻量优先**：零外部依赖，开箱即用
- **开发者友好**：清晰的CLI界面，丰富的输出格式
- **可扩展性**：模块化设计，易于添加新模型

### 技术选型
- **纯Python标准库**：确保最大兼容性
- **dataclass**：简洁的数据结构定义
- **ThreadPoolExecutor**：并行测试支持

### 后续迭代计划
- [ ] 支持真实API调用测试
- [ ] 添加更多AI提供商
- [ ] 支持自定义测试脚本
- [ ] Web Dashboard界面
- [ ] 历史数据对比分析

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

**ModelBench-CLI** 是一款**輕量級終端AI模型效能基準測試引擎**，幫助開發者快速評估和對比不同AI模型的效能表現。

### 解決的痛點
- 🤔 **模型選型困難**：面對眾多AI模型，不知道哪個最適合你的場景？
- 📊 **效能資料缺失**：官方資料不夠直觀，需要真實環境測試？
- 💰 **成本難以預估**：不同模型定價複雜，難以估算實際成本？
- ⚡ **效能差異不明**：延遲、吞吐量等關鍵指標缺乏對比？

### 自研差異化亮點
- 🚀 **零外部依賴**：純Python標準庫實現，無需安裝任何第三方套件
- 📊 **多維度評估**：延遲、吞吐量、成本、成功率全方位對比
- 🎨 **TUI視覺化**：終端介面即時顯示測試進度和結果
- 📝 **多格式報告**：支援JSON、CSV、Markdown、HTML多種輸出格式
- 🔧 **靈活配置**：支援自訂測試場景和模型配置

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🏎️ **延遲測試** | 測量TTFT（首字延遲）和總回應時間 |
| 📈 **吞吐量分析** | 計算tokens/second即時生成速度 |
| 💰 **成本計算** | 自動計算並對比不同模型的API呼叫成本 |
| 📊 **統計分析** | 平均值、中位數、P95/P99等完整統計指標 |
| 🔄 **並行測試** | 支援多模型並行基準測試 |
| 📋 **預設模型** | 內建OpenAI、Anthropic、Google等主流模型配置 |

---

## 🚀 快速開始

### 環境要求
- Python 3.8+
- 無需外部依賴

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
# 執行基準測試
modelbench run -m openai/gpt-4o,anthropic/claude-4-sonnet

# 比較所有模型
modelbench compare --all

# 列出可用模型
modelbench list models

# 產生HTML報告
modelbench report -f html -o report.html
```

---

## 📄 開源協議说明

本專案採用 **MIT License** 開源協議。

---

<a name="english"></a>
## 🎉 Introduction

**ModelBench-CLI** is a **lightweight terminal AI model performance benchmark engine** that helps developers quickly evaluate and compare the performance of different AI models.

### Problems Solved
- 🤔 **Model Selection Difficulty**: Faced with numerous AI models, unsure which one fits your scenario?
- 📊 **Lack of Performance Data**: Official data not intuitive enough, need real-world testing?
- 💰 **Hard to Estimate Costs**: Complex pricing across models makes actual cost estimation difficult?
- ⚡ **Unclear Performance Differences**: Lack of comparison on key metrics like latency and throughput?

### Key Differentiators
- 🚀 **Zero External Dependencies**: Pure Python standard library, no third-party packages required
- 📊 **Multi-dimensional Evaluation**: Comprehensive comparison of latency, throughput, cost, and success rate
- 🎨 **TUI Visualization**: Real-time progress and results display in terminal
- 📝 **Multi-format Reports**: Support for JSON, CSV, Markdown, and HTML output formats
- 🔧 **Flexible Configuration**: Support for custom test scenarios and model configurations

---

## ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🏎️ **Latency Testing** | Measure TTFT (Time to First Token) and total response time |
| 📈 **Throughput Analysis** | Calculate real-time tokens/second generation speed |
| 💰 **Cost Calculation** | Automatically calculate and compare API call costs across models |
| 📊 **Statistical Analysis** | Complete metrics including mean, median, P95/P99 |
| 🔄 **Parallel Testing** | Support for multi-model parallel benchmarking |
| 📋 **Preset Models** | Built-in configurations for OpenAI, Anthropic, Google, and more |

---

## 🚀 Quick Start

### Requirements
- Python 3.8+
- No external dependencies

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
# Run benchmark
modelbench run -m openai/gpt-4o,anthropic/claude-4-sonnet

# Compare all models
modelbench compare --all

# List available models
modelbench list models

# Generate HTML report
modelbench report -f html -o report.html
```

---

## 📖 Detailed Usage Guide

### Command Reference

#### 1. Run Benchmarks

```bash
# Test specific models
modelbench run -m openai/gpt-4o,anthropic/claude-4-sonnet,google/gemini-2.5-pro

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
# Method 1: Environment variables
export OPENAI_API_KEY="your-key"
export ANTHROPIC_API_KEY="your-key"
export GOOGLE_API_KEY="your-key"

# Method 2: Config command
modelbench config set openai.api_key YOUR_KEY
```

### Output Formats

| Format | Description | Use Case |
|--------|-------------|----------|
| `json` | Machine-readable | Automation |
| `csv` | Spreadsheet format | Excel analysis |
| `markdown` | Documentation format | Project docs |
| `html` | Web format | Visualization |

---

## 💡 Design Philosophy & Roadmap

### Design Principles
- **Lightweight First**: Zero external dependencies, works out of the box
- **Developer Friendly**: Clear CLI interface, rich output formats
- **Extensibility**: Modular design, easy to add new models

### Tech Stack
- **Pure Python Standard Library**: Ensures maximum compatibility
- **dataclass**: Clean data structure definitions
- **ThreadPoolExecutor**: Parallel testing support

### Roadmap
- [ ] Support for real API call testing
- [ ] Add more AI providers
- [ ] Support custom test scripts
- [ ] Web Dashboard interface
- [ ] Historical data comparison analysis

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
