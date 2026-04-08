import * as fs from 'fs';
import * as path from 'path';
import { generateHTMLReport, RecordReport } from './report_generator';

function main() {
  const projectRoot = path.resolve(__dirname, '..');
  const reportPath = path.join(projectRoot, 'output', 'report.json');

  if (!fs.existsSync(reportPath)) {
    console.error('报告文件不存在，请先运行 main.py 并添加 --report 参数生成报告');
    console.error(`期望路径: ${reportPath}`);
    process.exit(1);
  }

  const reportData = JSON.parse(fs.readFileSync(reportPath, 'utf-8'));
  const records: RecordReport[] = reportData.records || [];

  const htmlPath = path.join(projectRoot, 'output', 'report.html');
  generateHTMLReport(records, htmlPath);

  console.log(`\n✅ HTML 可视化报告已生成`);
  console.log(`📊 报告路径: ${htmlPath}`);
}

main();