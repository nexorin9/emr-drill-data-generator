from pathlib import Path
from typing import Optional
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from ..models.medical_record import MedicalRecord

# Try to register Chinese font, fall back to Helvetica if not available
try:
    import os
    font_paths = [
        os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts', 'msyh.ttc'),
        os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts', 'simsun.ttc'),
        '/usr/share/fonts/truetype/wqy/wqy-microhei.ttc',
        '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    ]
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                pdfmetrics.registerFont(TTFont('ChineseFont', font_path))
                CHINESE_FONT = 'ChineseFont'
                break
            except Exception:
                continue
    else:
        CHINESE_FONT = 'Helvetica'
except Exception:
    CHINESE_FONT = 'Helvetica'


class PDFExporter:
    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export(self, record: MedicalRecord, filename: Optional[str] = None) -> str:
        if filename is None:
            filename = f"{record.record_id}.pdf"

        filepath = self.output_dir / filename

        doc = SimpleDocTemplate(
            str(filepath),
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm
        )

        styles = getSampleStyleSheet()
        story = []

        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            alignment=1,
            spaceAfter=20
        )

        story.append(Paragraph(f"病历记录 #{record.record_id}", title_style))
        story.append(Spacer(1, 0.3*cm))

        if record.drill_mode:
            drill_style = ParagraphStyle(
                'DrillMode',
                parent=styles['Normal'],
                textColor=colors.red,
                fontSize=12,
                alignment=1
            )
            story.append(Paragraph("【演练模式 - 含预设缺陷】", drill_style))
            story.append(Spacer(1, 0.5*cm))

        story.append(Paragraph("患者信息", styles['Heading2']))
        patient_data = [
            ["患者ID", record.patient.patient_id],
            ["姓名", record.patient.name],
            ["性别/年龄", f"{record.patient.gender} / {record.patient.age}岁"],
            ["入院时间", record.patient.admission_time.strftime('%Y-%m-%d %H:%M')],
            ["科室/病区", f"{record.patient.department} / {record.patient.ward}"],
            ["床位", record.patient.bed_number],
            ["主治医师", record.patient.admitting_doctor],
            ["主诉", record.patient.chief_complaint]
        ]

        patient_table = Table(patient_data, colWidths=[4*cm, 12*cm])
        patient_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), CHINESE_FONT),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BACKGROUND', (0, 0), (0, -1), colors.Color(0.9, 0.9, 0.9))
        ]))
        story.append(patient_table)
        story.append(Spacer(1, 0.5*cm))

        for section_id, section in record.sections.items():
            section_defects = record.get_defects_by_section(section_id)

            story.append(Paragraph(f"{section.section_name}", styles['Heading3']))

            if section.timestamp:
                story.append(Paragraph(
                    f"记录时间: {section.timestamp.strftime('%Y-%m-%d %H:%M')}",
                    styles['Normal']
                ))

            for field_id, value in section.field_values.items():
                if value is None or value == "":
                    continue

                field_defect = next((d for d in section_defects if d.field_id == field_id), None)

                if field_defect:
                    field_text = f"<b>{field_id}</b>: {str(value)}"
                    p = Paragraph(field_text, styles['Normal'])
                    story.append(p)

                    defect_style = ParagraphStyle(
                        'Defect',
                        parent=styles['Normal'],
                        textColor=colors.red,
                        fontSize=9,
                        leftIndent=20
                    )
                    story.append(Paragraph(
                        f"⚠ 缺陷: {field_defect.description} (severity: {field_defect.severity.value})",
                        defect_style
                    ))
                else:
                    p = Paragraph(f"<b>{field_id}</b>: {str(value)}", styles['Normal'])
                    story.append(p)

            story.append(Spacer(1, 0.3*cm))

        if record.defects:
            story.append(PageBreak())
            story.append(Paragraph("缺陷清单", styles['Heading2']))

            defect_data = [["#", "章节", "类型", "严重程度", "描述"]]
            for i, defect in enumerate(record.defects, 1):
                defect_data.append([
                    str(i),
                    defect.section_id,
                    defect.defect_type.value,
                    defect.severity.value,
                    defect.description
                ])

            defect_table = Table(defect_data, colWidths=[1*cm, 3*cm, 4*cm, 2*cm, 6*cm])
            defect_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, -1), CHINESE_FONT),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('BACKGROUND', (0, 0), (-1, 0), colors.Color(0.8, 0.8, 0.8)),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.Color(0.95, 0.95, 0.95)])
            ]))
            story.append(defect_table)

        doc.build(story)
        return str(filepath)