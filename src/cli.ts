#!/usr/bin/env node

import { Command } from 'commander';
import { execSync } from 'child_process';
import * as path from 'path';
import * as fs from 'fs';

const program = new Command();

program
  .name('emr-drill')
  .description('病历演练数据生成器 - CLI')
  .version('1.0.0');

program
  .command('generate')
  .description('生成病历数据')
  .option('-c, --count <number>', '生成数量', '1')
  .option('-o, --output <dir>', '输出目录', 'output')
  .option('-f, --format <format>', '输出格式 (json|pdf|both)', 'both')
  .option('-d, --drill-mode', '演练模式（含缺陷）', false)
  .option('-n, --defect-count <number>', '缺陷数量', '5')
  .option('-s, --seed <number>', '随机种子', undefined)
  .action((options) => {
    const projectRoot = path.resolve(__dirname, '..');
    const pythonExe = process.platform === 'win32' ? 'python' : 'python3';

    const args = [
      path.join(projectRoot, 'src', 'cli.py'),
      '--rules', path.join(projectRoot, 'data', 'emr_rules_admission.yaml'),
      '--count', options.count,
      '--output', path.isAbsolute(options.output) ? options.output : path.join(projectRoot, options.output),
      '--format', options.format,
    ];

    if (options.drillMode) {
      args.push('--drill-mode');
      args.push('--defect-count', options.defectCount);
    }

    if (options.seed !== undefined) {
      args.push('--seed', options.seed);
    }

    console.log(`正在调用 Python 核心引擎生成病历...`);

    try {
      const output = execSync(`${pythonExe} ${args.join(' ')}`, {
        cwd: projectRoot,
        encoding: 'utf-8',
        stdio: ['pipe', 'pipe', 'pipe']
      });
      console.log(output);
    } catch (error: any) {
      console.error('执行失败:', error.message);
      if (error.stderr) {
        console.error('错误详情:', error.stderr);
      }
      process.exit(1);
    }
  });

program
  .command('preview <record_id>')
  .description('预览指定病历（需先生成）')
  .action((recordId) => {
    const outputDir = path.resolve(__dirname, '..', 'output');
    const jsonPath = path.join(outputDir, `${recordId}.json`);

    if (!fs.existsSync(jsonPath)) {
      console.error(`病历 ${recordId} 不存在，请先运行 generate 命令`);
      process.exit(1);
    }

    const data = JSON.parse(fs.readFileSync(jsonPath, 'utf-8'));

    console.log('\n========== 病历预览 ==========');
    console.log(`ID: ${data.record_id}`);
    console.log(`状态: ${data.metadata.status}`);
    console.log(`演练模式: ${data.metadata.drill_mode ? '是' : '否'}`);
    console.log(`章节数: ${data.metadata.validation_summary.total_sections}`);
    console.log(`完成率: ${data.metadata.validation_summary.completion_rate}`);
    console.log(`缺陷数: ${data.metadata.validation_summary.total_defects}`);

    if (data.metadata.validation_summary.total_defects > 0) {
      console.log('\n--- 缺陷列表 ---');
      for (const defect of data.defects) {
        console.log(`  [${defect.severity.toUpperCase()}] ${defect.description}`);
        console.log(`    → 整改建议: ${defect.expected_fix}`);
      }
    }
    console.log('==============================\n');
  });

program.parse(process.argv);