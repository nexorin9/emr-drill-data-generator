# EMR Drill Data Generator

## Project Description

Models EMR (Electronic Medical Record) quality control rule matrices (required fields × time points × mutual exclusion logic) as an executable rule engine, automatically generating compliant simulated medical records (both normal and "intentionally defective" drill versions) for quality control rule testing and new employee training.

### Core Features

- **Quality Control Rule Modeling Engine**: Supports YAML/JSON configuration for required fields, time points, and mutual exclusion logic
- **Simulated EMR Generator**: Generates clinically compliant mock data based on Faker
- **Defect Injection Module**: Supports multiple defect types (missing signatures, time contradictions, format violations, etc.)
- **Drill Difficulty Presets**: Light / Standard / Intensive - three configurable levels
- **Multi-format Export**: JSON + PDF dual format output
- **Dual CLI Touchpoints**: Python CLI (core engine) + TypeScript CLI (interactive wrapper)
- **HTML Visualization Report**: Interactive medical record overview and defect analysis

### Technical Architecture

```
emr-drill-data-generator/
├── src/
│   ├── rules/          # Quality control rule modeling
│   │   ├── field_rule.py
│   │   ├── section_rule.py
│   │   ├── mutual_exclusion_rule.py
│   │   └── rule_matrix.py
│   ├── models/         # Data models
│   │   ├── patient.py
│   │   ├── medical_record.py
│   │   ├── record_section.py
│   │   └── defect.py
│   ├── generators/     # Core generators
│   │   ├── normal_record_generator.py
│   │   └── defect_injector.py
│   ├── exporters/      # Exporters
│   │   ├── json_exporter.py
│   │   └── pdf_exporter.py
│   ├── config/         # Configuration management
│   │   └── drill_config_manager.py
│   ├── cli.py          # Python CLI
│   └── main.py         # Main entry point
├── data/
│   ├── emr_rules_admission.yaml   # Admission record rules
│   ├── emr_rules_surgery.yaml     # Surgery record rules
│   ├── emr_rules_discharge.yaml   # Discharge record rules
│   └── defect_templates_extended.json
├── tests/
│   ├── test_rules.py
│   └── test_generators.py
├── output/             # Generated EMR output directory
└── README.md
```

## Installation

```bash
# Python dependencies
pip install -r requirements.txt

# TypeScript dependencies
npm install

# Build TypeScript
npm run build
```

## Usage

### Python CLI

```bash
# Generate 5 standard drill medical records
python src/main.py -c 5 -p standard

# Generate 3 light drill medical records (light defects only)
python src/main.py -c 3 -p light

# Generate 10 intensive drill medical records
python src/main.py -c 10 -p intensive

# Generate normal medical records (no defects)
python src/main.py -c 5 --preset light --defect-count 0

# Specify output format (JSON only)
python src/main.py -c 5 -f json

# Specify random seed (reproducible)
python src/main.py -c 5 -s 42

# Generate summary report
python src/main.py -c 10 --report
```

### TypeScript CLI

```bash
# Generate medical records
npm start -- generate -c 5 -p standard

# Preview medical record
npm start -- preview MRXXXXXXXX

# Use drill mode
npm start -- generate -c 5 -d -n 5
```

### Command Line Arguments

| Argument | Short | Description | Default |
|----------|-------|-------------|---------|
| `--rules` | `-r` | Quality control rule config file path | `data/emr_rules_admission.yaml` |
| `--count` | `-c` | Number of medical records to generate | `5` |
| `--output` | `-o` | Output directory | `output` |
| `--format` | `-f` | Output format: `json`/`pdf`/`both` | `both` |
| `--preset` | `-p` | Drill difficulty: `light`/`standard`/`intensive` | `standard` |
| `--seed` | `-s` | Random seed (for reproducibility) | `None` |
| `--report` | | Generate summary report JSON | `False` |

### Drill Difficulty Presets

| Preset | Defect Count | Severity Distribution |
|--------|--------------|----------------------|
| Light | 1-3 | Mostly minor (60%) |
| Standard | 3-6 | Mostly moderate (50%) |
| Intensive | 6-10 | Mostly severe (40%) |

## Defect Types

| Defect Type | Description | Severity |
|-------------|-------------|----------|
| `MISSING_SIGNATURE` | Missing signature | Critical |
| `MISSING_FIELD` | Required field not filled | Major |
| `DATE_INCONSISTENCY` | Date contradiction | Critical |
| `TIME_SEQUENCE_ERROR` | Time sequence error | Critical |
| `FORMAT_VIOLATION` | Format violation | Minor |
| `DELAYED_RECORDING` | Delayed recording | Major |
| `INCOMPLETE_CONTENT` | Incomplete content | Major |

## Extending Rule Configuration

Edit `data/emr_rules_*.yaml` files to customize section and field rules:

```yaml
sections:
  - section_id: my_section
    section_name: My Section
    required: true
    max_age_hours: 48
    depends_on_sections:
      - other_section
    fields:
      - field_id: my_field
        field_name: My Field
        type: text
        required: true
        min_length: 10
        max_length: 500
```

---

## Support the Author

If you find this project helpful, feel free to buy me a coffee! ☕

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Chain | Address |
|-------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
