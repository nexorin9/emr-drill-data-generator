# 病历演练数据生成器

## 项目说明

将病历质控规则矩阵（必填项×时间节点×互斥逻辑）建模为可执行规则引擎，自动生成符合规范的模拟病历（含正常版和「故意植入缺陷」演练版），用于质控规则测试和新员工培训。

### 核心功能

- **质控规则建模引擎**：支持 YAML/JSON 配置必填项、时间节点、互斥逻辑
- **模拟病历生成器**：基于 Faker 生成符合临床规范的模拟数据
- **缺陷植入模块**：支持多种缺陷类型（缺签字、时间矛盾、格式违规等）
- **演练难度预设**：Light / Standard / Intensive 三档可配置
- **多格式导出**：JSON + PDF 双格式输出
- **CLI 双触点**：Python CLI（核心引擎）+ TypeScript CLI（交互包装）
- **HTML 可视化报告**：交互式病历概览和缺陷分析

### 技术架构

```
emr-drill-data-generator/
├── src/
│   ├── rules/          # 质控规则建模
│   │   ├── field_rule.py
│   │   ├── section_rule.py
│   │   ├── mutual_exclusion_rule.py
│   │   └── rule_matrix.py
│   ├── models/         # 数据模型
│   │   ├── patient.py
│   │   ├── medical_record.py
│   │   ├── record_section.py
│   │   └── defect.py
│   ├── generators/     # 核心生成器
│   │   ├── normal_record_generator.py
│   │   └── defect_injector.py
│   ├── exporters/      # 导出器
│   │   ├── json_exporter.py
│   │   └── pdf_exporter.py
│   ├── config/         # 配置管理
│   │   └── drill_config_manager.py
│   ├── cli.py          # Python CLI
│   └── main.py         # 主程序入口
├── data/
│   ├── emr_rules_admission.yaml   # 入院记录规则
│   ├── emr_rules_surgery.yaml     # 手术记录规则
│   ├── emr_rules_discharge.yaml   # 出院记录规则
│   └── defect_templates_extended.json
├── tests/
│   ├── test_rules.py
│   └── test_generators.py
├── output/             # 生成病历输出目录
└── README.md
```

## 安装

```bash
# Python 依赖
pip install -r requirements.txt

# TypeScript 依赖
npm install

# 构建 TypeScript
npm run build
```

## 使用方法

### Python CLI

```bash
# 生成5份标准演练病历
python src/main.py -c 5 -p standard

# 生成3份轻度演练病历（仅轻度缺陷）
python src/main.py -c 3 -p light

# 生成10份强化演练病历
python src/main.py -c 10 -p intensive

# 生成正常病历（无缺陷）
python src/main.py -c 5 --preset light --defect-count 0

# 指定输出格式（仅JSON）
python src/main.py -c 5 -f json

# 指定随机种子（可复现）
python src/main.py -c 5 -s 42

# 生成汇总报告
python src/main.py -c 10 --report
```

### TypeScript CLI

```bash
# 生成病历
npm start -- generate -c 5 -p standard

# 预览病历
npm start -- preview MRXXXXXXXX

# 使用演练模式
npm start -- generate -c 5 -d -n 5
```

### 命令行参数说明

| 参数 | 简写 | 说明 | 默认值 |
|------|------|------|--------|
| `--rules` | `-r` | 质控规则配置文件路径 | `data/emr_rules_admission.yaml` |
| `--count` | `-c` | 生成病历数量 | `5` |
| `--output` | `-o` | 输出目录 | `output` |
| `--format` | `-f` | 输出格式：`json`/`pdf`/`both` | `both` |
| `--preset` | `-p` | 演练难度：`light`/`standard`/`intensive` | `standard` |
| `--seed` | `-s` | 随机种子（用于复现） | `None` |
| `--report` | | 生成汇总报告 JSON | `False` |

### 演练难度预设

| 预设 | 缺陷数量 | 严重程度分布 |
|------|----------|--------------|
| Light（轻度） | 1-3 个 | 轻度为主（60%） |
| Standard（标准） | 3-6 个 | 中等为主（50%） |
| Intensive（强化） | 6-10 个 | 严重为主（40%） |

## 缺陷类型

| 缺陷类型 | 说明 | 严重程度 |
|----------|------|----------|
| `MISSING_SIGNATURE` | 缺少签名 | Critical |
| `MISSING_FIELD` | 必填字段未填写 | Major |
| `DATE_INCONSISTENCY` | 日期矛盾 | Critical |
| `TIME_SEQUENCE_ERROR` | 时间顺序错误 | Critical |
| `FORMAT_VIOLATION` | 格式违规 | Minor |
| `DELAYED_RECORDING` | 延迟书写 | Major |
| `INCOMPLETE_CONTENT` | 内容不完整 | Major |

## 扩展规则配置

编辑 `data/emr_rules_*.yaml` 文件自定义章节和字段规则：

```yaml
sections:
  - section_id: my_section
    section_name: 我的章节
    required: true
    max_age_hours: 48
    depends_on_sections:
      - other_section
    fields:
      - field_id: my_field
        field_name: 我的字段
        type: text
        required: true
        min_length: 10
        max_length: 500
```

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
