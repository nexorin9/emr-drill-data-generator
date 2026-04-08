#!/usr/bin/env python3
import argparse
import sys
import json
import random
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.generators.normal_record_generator import NormalRecordGenerator
from src.generators.defect_injector import DefectInjector
from src.exporters.json_exporter import JSONExporter
from src.exporters.pdf_exporter import PDFExporter
from src.rules.rule_matrix import RuleMatrix
from src.config.drill_config_manager import DrillConfigManager, DrillPreset


def resolve_rules_path(rules_path: str) -> Path:
    p = Path(rules_path)
    if p.exists():
        return p

    alt = Path(__file__).parent.parent / rules_path
    if alt.exists():
        return alt

    raise FileNotFoundError(f"规则配置文件未找到: {rules_path}")


def resolve_output_dir(output_dir: str) -> Path:
    p = Path(output_dir)
    p.mkdir(parents=True, exist_ok=True)
    return p


def generate_batch(
    rule_matrix: RuleMatrix,
    config_manager: DrillConfigManager,
    count: int,
    output_dir: Path,
    output_format: str,
    seed: int = None
) -> dict:
    normal_gen = NormalRecordGenerator(rule_matrix)
    defect_injector = DefectInjector(seed=seed)
    json_exporter = JSONExporter(str(output_dir))
    pdf_exporter = PDFExporter(str(output_dir))

    config = config_manager.get_config()
    min_defects, max_defects = config.defect_count_range

    results = []

    for i in range(count):
        if seed is not None:
            random.seed(seed + i)

        record = normal_gen.generate()
        record.drill_mode = False

        defect_count = random.randint(min_defects, max_defects)
        if defect_count > 0:
            record.drill_mode = True
            severity_weights = config_manager.get_severity_weights()
            severity_filter = []
            if severity_weights.get('critical', 0) > 0:
                severity_filter.append('critical')
            if severity_weights.get('major', 0) > 0:
                severity_filter.append('major')
            if severity_weights.get('minor', 0) > 0:
                severity_filter.append('minor')

            record = defect_injector.inject(
                record,
                defect_count=defect_count,
                severity_filter=severity_filter if severity_filter else None
            )

        if output_format in ['json', 'both']:
            json_exporter.export(record)

        if output_format in ['pdf', 'both']:
            pdf_exporter.export(record)

        results.append({
            "record_id": record.record_id,
            "patient_name": record.patient.name,
            "department": record.patient.department,
            "admission_time": record.patient.admission_time.isoformat(),
            "status": record.status.value,
            "drill_mode": record.drill_mode,
            "sections_count": len(record.sections),
            "completion_rate": f"{sum(1 for s in record.sections.values() if s.completed) / max(1, len(record.sections)) * 100:.1f}%",
            "defects": record.to_dict()["defects"],
            "defect_summary": {
                "total": len(record.defects),
                "by_severity": {
                    "critical": sum(1 for d in record.defects if d.severity.value == "critical"),
                    "major": sum(1 for d in record.defects if d.severity.value == "major"),
                    "minor": sum(1 for d in record.defects if d.severity.value == "minor")
                },
                "by_type": dict.fromkeys([d.defect_type.value for d in record.defects], 0)
            }
        })

        for d in record.defects:
            dtype = d.defect_type.value
            if dtype in results[-1]["defect_summary"]["by_type"]:
                results[-1]["defect_summary"]["by_type"][dtype] += 1

    return results


def main():
    parser = argparse.ArgumentParser(description='病历演练数据生成器')
    parser.add_argument('--rules', '-r', default='data/emr_rules_admission.yaml',
                        help='质控规则配置文件路径')
    parser.add_argument('--count', '-c', type=int, default=5,
                        help='生成病历数量')
    parser.add_argument('--output', '-o', default='output',
                        help='输出目录')
    parser.add_argument('--format', '-f', choices=['json', 'pdf', 'both'], default='both',
                        help='输出格式')
    parser.add_argument('--preset', '-p', choices=['light', 'standard', 'intensive'], default='standard',
                        help='演练难度预设')
    parser.add_argument('--seed', '-s', type=int, default=None,
                        help='随机种子（用于复现）')
    parser.add_argument('--report', action='store_true',
                        help='生成汇总报告JSON')

    args = parser.parse_args()

    print(f"=" * 50)
    print(f"病历演练数据生成器 v1.0.0")
    print(f"=" * 50)
    print(f"规则配置: {args.rules}")
    print(f"演练预设: {args.preset}")
    print(f"生成数量: {args.count}")
    print()

    rules_path = resolve_rules_path(args.rules)
    output_dir = resolve_output_dir(args.output)

    print(f"正在加载规则配置...")
    rule_matrix = RuleMatrix.from_yaml(str(rules_path))
    print(f"规则加载完成: {len(rule_matrix.section_rules)} 个章节, {sum(len(v) for v in rule_matrix.field_rules.values())} 个字段")

    config_manager = DrillConfigManager.from_preset(DrillPreset(args.preset))
    print(f"演练配置: {config_manager.get_config().preset_name}")
    print()

    print(f"开始生成病历...")
    results = generate_batch(
        rule_matrix=rule_matrix,
        config_manager=config_manager,
        count=args.count,
        output_dir=output_dir,
        output_format=args.format,
        seed=args.seed
    )

    print()
    print(f"生成完成! 共 {len(results)} 份病历")
    print(f"输出目录: {output_dir.absolute()}")

    if args.report:
        report_path = output_dir / "report.json"
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump({
                "generated_at": datetime.now().isoformat(),
                "total_records": len(results),
                "records": results,
                "summary": {
                    "total_defects": sum(r["defect_summary"]["total"] for r in results),
                    "drill_mode_count": sum(1 for r in results if r["drill_mode"]),
                    "normal_count": sum(1 for r in results if not r["drill_mode"])
                }
            }, f, ensure_ascii=False, indent=2)
        print(f"汇总报告: {report_path}")

    print(f"=" * 50)


if __name__ == '__main__':
    main()