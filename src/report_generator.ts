import * as fs from 'fs';
import * as path from 'path';

interface DefectSummary {
  total: number;
  by_severity: { critical: number; major: number; minor: number };
  by_type: Record<string, number>;
}

interface RecordReport {
  record_id: string;
  patient_name: string;
  department: string;
  admission_time: string;
  status: string;
  drill_mode: boolean;
  sections_count: number;
  completion_rate: string;
  defects: any[];
  defect_summary: DefectSummary;
}

function getSeverityBadge(severity: { critical: number; major: number; minor: number }): string {
  if (severity.critical > 0) return 'critical';
  if (severity.major > 0) return 'major';
  return 'minor';
}

export function generateHTMLReport(records: RecordReport[], outputPath: string): void {
  const html = generateHTML(records);
  fs.writeFileSync(outputPath, html, 'utf-8');
  console.log(`HTML报告已生成: ${outputPath}`);
}

function generateHTML(records: RecordReport[]): string {
  const totalRecords = records.length;
  const drillModeRecords = records.filter(r => r.drill_mode).length;
  const totalDefects = records.reduce((sum, r) => sum + r.defect_summary.total, 0);
  const criticalDefects = records.reduce((sum, r) => sum + r.defect_summary.by_severity.critical, 0);

  const recordsRows = records.map(r => `
    <tr class="${r.drill_mode ? 'drill-record' : ''}">
      <td>${r.record_id}</td>
      <td>${r.patient_name}</td>
      <td>${r.department}</td>
      <td>${r.admission_time.substring(0, 10)}</td>
      <td>${r.completion_rate}</td>
      <td class="${r.defect_summary.total > 0 ? 'has-defects' : 'no-defects'}">
        ${r.defect_summary.total > 0 ? `<span class="badge badge-${getSeverityBadge(r.defect_summary.by_severity)}">${r.defect_summary.total}</span>` : '无'}
      </td>
      <td>${r.drill_mode ? '<span class="badge badge-drill">演练</span>' : '<span class="badge badge-normal">正常</span>'}</td>
      <td><button class="btn-detail" onclick="showDetail('${r.record_id}')">查看</button></td>
    </tr>
  `).join('');

  return `<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>病历演练数据生成器 - 报告</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f5f7fa; color: #333; padding: 20px; }
    .container { max-width: 1200px; margin: 0 auto; }
    h1 { color: #1a1a2e; margin-bottom: 20px; }
    .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 30px; }
    .stat-card { background: white; border-radius: 8px; padding: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
    .stat-card .label { font-size: 13px; color: #888; margin-bottom: 8px; }
    .stat-card .value { font-size: 28px; font-weight: bold; color: #1a1a2e; }
    .stat-card.drill .value { color: #e74c3c; }
    .stat-card.defects .value { color: #f39c12; }
    table { width: 100%; background: white; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
    th { background: #34495e; color: white; padding: 12px 15px; text-align: left; font-size: 13px; }
    td { padding: 12px 15px; border-bottom: 1px solid #eee; font-size: 13px; }
    tr:last-child td { border-bottom: none; }
    tr:hover { background: #f8f9fa; }
    tr.drill-record { background: #fff5f5; }
    .badge { display: inline-block; padding: 3px 8px; border-radius: 12px; font-size: 11px; font-weight: bold; }
    .badge-critical { background: #e74c3c; color: white; }
    .badge-major { background: #f39c12; color: white; }
    .badge-minor { background: #3498db; color: white; }
    .badge-drill { background: #e74c3c; color: white; }
    .badge-normal { background: #27ae60; color: white; }
    .has-defects { color: #e74c3c; font-weight: bold; }
    .no-defects { color: #27ae60; }
    .btn-detail { background: #3498db; color: white; border: none; padding: 5px 12px; border-radius: 4px; cursor: pointer; font-size: 12px; }
    .btn-detail:hover { background: #2980b9; }
    .modal { display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.5); z-index: 1000; }
    .modal.active { display: flex; align-items: center; justify-content: center; }
    .modal-content { background: white; border-radius: 8px; max-width: 800px; width: 90%; max-height: 80vh; overflow-y: auto; padding: 25px; }
    .modal-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
    .modal-close { background: none; border: none; font-size: 24px; cursor: pointer; color: #888; }
    .section-card { background: #f8f9fa; border-radius: 6px; padding: 15px; margin-bottom: 15px; }
    .section-title { font-weight: bold; color: #34495e; margin-bottom: 10px; font-size: 14px; }
    .field-row { display: flex; padding: 5px 0; border-bottom: 1px solid #eee; font-size: 13px; }
    .field-row:last-child { border-bottom: none; }
    .field-name { width: 150px; color: #888; flex-shrink: 0; }
    .field-value { flex: 1; word-break: break-all; }
    .defect-tag { background: #e74c3c; color: white; padding: 2px 6px; border-radius: 3px; font-size: 10px; margin-left: 8px; }
  </style>
</head>
<body>
  <div class="container">
    <h1>📋 病历演练数据生成报告</h1>

    <div class="stats">
      <div class="stat-card">
        <div class="label">生成病历总数</div>
        <div class="value">${totalRecords}</div>
      </div>
      <div class="stat-card drill">
        <div class="label">演练模式病历</div>
        <div class="value">${drillModeRecords}</div>
      </div>
      <div class="stat-card defects">
        <div class="label">缺陷总数</div>
        <div class="value">${totalDefects}</div>
      </div>
      <div class="stat-card defects">
        <div class="label">严重缺陷</div>
        <div class="value">${criticalDefects}</div>
      </div>
    </div>

    <table>
      <thead>
        <tr>
          <th>病历ID</th>
          <th>患者姓名</th>
          <th>科室</th>
          <th>入院日期</th>
          <th>完成率</th>
          <th>缺陷数</th>
          <th>类型</th>
          <th>操作</th>
        </tr>
      </thead>
      <tbody>
        ${recordsRows}
      </tbody>
    </table>
  </div>

  <div class="modal" id="detailModal">
    <div class="modal-content">
      <div class="modal-header">
        <h2 id="modalTitle">病历详情</h2>
        <button class="modal-close" onclick="closeModal()">&times;</button>
      </div>
      <div id="modalBody"></div>
    </div>
  </div>

  <script>
    const recordData = ${JSON.stringify(records)};

    function getSeverityBadge(severity) {
      if (severity.critical > 0) return 'critical';
      if (severity.major > 0) return 'major';
      return 'minor';
    }

    function showDetail(recordId) {
      const record = recordData.find(r => r.record_id === recordId);
      if (!record) return;

      document.getElementById('modalTitle').textContent = '病历 #' + recordId;

      let html = '<div class="section-card"><div class="section-title">基本信息</div>';
      html += '<div class="field-row"><span class="field-name">患者姓名</span><span class="field-value">' + record.patient_name + '</span></div>';
      html += '<div class="field-row"><span class="field-name">科室</span><span class="field-value">' + record.department + '</span></div>';
      html += '<div class="field-row"><span class="field-name">入院时间</span><span class="field-value">' + record.admission_time + '</span></div>';
      html += '</div>';

      if (record.defects.length > 0) {
        html += '<div class="section-card"><div class="section-title">缺陷清单 (' + record.defects.length + ')</div>';
        for (const d of record.defects) {
          html += '<div class="field-row">';
          html += '<span class="field-name">' + d.defect_type + '</span>';
          html += '<span class="field-value">' + d.description + '<span class="defect-tag">' + d.severity + '</span></span>';
          html += '</div>';
        }
        html += '</div>';
      }

      document.getElementById('modalBody').innerHTML = html;
      document.getElementById('detailModal').classList.add('active');
    }

    function closeModal() {
      document.getElementById('detailModal').classList.remove('active');
    }

    document.getElementById('detailModal').addEventListener('click', function(e) {
      if (e.target === this) closeModal();
    });
  </script>
</body>
</html>`;
}

export { RecordReport, DefectSummary };
