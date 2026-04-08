import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.generators.normal_record_generator import NormalRecordGenerator
from src.generators.defect_injector import DefectInjector
from src.exporters.json_exporter import JSONExporter
from src.exporters.pdf_exporter import PDFExporter
from src.rules.rule_matrix import RuleMatrix


def main():
    parser = argparse.ArgumentParser(description='病历演练数据生成器')
    parser.add_argument('--rules', '-r', default='data/emr_rules_admission.yaml',
                        help='质控规则配置文件路径')
    parser.add_argument('--count', '-c', type=int, default=1,
                        help='生成病历数量')
    parser.add_argument('--output', '-o', default='output',
                        help='输出目录')
    parser.add_argument('--format', '-f', choices=['json', 'pdf', 'both'], default='both',
                        help='输出格式')
    parser.add_argument('--drill-mode', '-d', action='store_true',
                        help='生成含缺陷的演练病历')
    parser.add_argument('--defect-count', type=int, default=5,
                        help='植入缺陷数量（drill模式下有效）')
    parser.add_argument('--seed', type=int, default=None,
                        help='随机种子（用于复现）')

    args = parser.parse_args()

    print(f"正在加载规则配置: {args.rules}")
    rule_matrix = RuleMatrix.from_yaml(args.rules)
    print(f"规则加载完成，共 {len(rule_matrix.section_rules)} 个章节")

    normal_gen = NormalRecordGenerator(rule_matrix)
    defect_injector = DefectInjector(seed=args.seed)

    json_exporter = JSONExporter(args.output)
    pdf_exporter = PDFExporter(args.output)

    for i in range(args.count):
        print(f"\n正在生成病历 {i+1}/{args.count}...")

        record = normal_gen.generate()
        record.drill_mode = args.drill_mode

        if args.drill_mode:
            print(f"  正在植入 {args.defect_count} 个缺陷...")
            record = defect_injector.inject(record, defect_count=args.defect_count)
            print(f"  缺陷植入完成，共 {len(record.defects)} 个缺陷")

        if args.format in ['json', 'both']:
            json_path = json_exporter.export(record)
            print(f"  JSON导出: {json_path}")

        if args.format in ['pdf', 'both']:
            pdf_path = pdf_exporter.export(record)
            print(f"  PDF导出: {pdf_path}")

        status = "[演练模式]" if record.drill_mode else "[正常]"
        print(f"  病历ID: {record.record_id} {status} - 完成")

    print(f"\n生成完成！共 {args.count} 份病历，输出目录: {args.output}")


if __name__ == '__main__':
    main()