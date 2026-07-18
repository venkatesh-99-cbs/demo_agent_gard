import datetime
import io
from typing import Dict, Any, List
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

class ReportGenerator:
    @staticmethod
    def generate_pdf_report(scan_data: Dict[str, Any], repository_data: Dict[str, Any], findings: List[Dict[str, Any]]) -> io.BytesIO:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
        story = []
        styles = getSampleStyleSheet()

        # Custom styles
        title_style = ParagraphStyle(
            'TitleStyle',
            parent=styles['Heading1'],
            fontSize=22,
            textColor=colors.HexColor('#a78bfa'),
            spaceAfter=12
        )
        subtitle_style = ParagraphStyle(
            'SubTitleStyle',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#4b5563'),
            spaceAfter=20
        )
        section_heading = ParagraphStyle(
            'SectionHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#818cf8'),
            spaceBefore=12,
            spaceAfter=6
        )
        body_style = ParagraphStyle(
            'BodyStyle',
            parent=styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#1f2937'),
            leading=13
        )
        recommendation_style = ParagraphStyle(
            'RecStyle',
            parent=styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#064e3b'),
            leading=13
        )

        # Header Title
        story.append(Paragraph("🛡️ AgentShield AI - Repository Trust Platform", title_style))
        story.append(Paragraph("Security Compliance & Trust Score PDF Report", subtitle_style))
        story.append(Spacer(1, 10))

        # Trust Score Summary Card
        score_data = [
            [Paragraph("<b>REPOSITORY</b>", styles['Normal']), Paragraph(repository_data.get('full_name', 'N/A'), styles['Normal'])],
            [Paragraph("<b>OVERALL TRUST SCORE</b>", styles['Normal']), Paragraph(f"<b>{scan_data.get('overall_trust_score', 100.0)} / 100</b>", styles['Normal'])],
            [Paragraph("<b>DEPLOYMENT DECISION</b>", styles['Normal']), Paragraph(f"<b>{scan_data.get('deployment_decision', 'N/A')}</b>", styles['Normal'])],
            [Paragraph("<b>SCANNED AT</b>", styles['Normal']), Paragraph(scan_data.get('scanned_at', 'N/A'), styles['Normal'])],
            [Paragraph("<b>COMMIT SHA / BRANCH</b>", styles['Normal']), Paragraph(f"{scan_data.get('commit_sha', 'N/A')} ({repository_data.get('default_branch', 'main')})", styles['Normal'])],
        ]
        score_table = Table(score_data, colWidths=[160, 380])
        score_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f3f4f6')),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e7eb')),
            ('PADDING', (0, 0), (-1, -1), 6),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
        ]))
        story.append(score_table)
        story.append(Spacer(1, 15))

        # AI Summary Section
        story.append(Paragraph("AI Summary & Compliance Diagnostics", section_heading))
        story.append(Paragraph(scan_data.get('ai_summary', 'N/A') or 'N/A', body_style))
        story.append(Spacer(1, 12))

        # Risks & Recommendations
        story.append(Paragraph("Identified Risks", ParagraphStyle('RedHeading', parent=section_heading, textColor=colors.HexColor('#ef4444'))))
        story.append(Paragraph((scan_data.get('top_risks', 'No major risks identified.') or 'No major risks identified.').replace('\n', '<br/>'), body_style))
        story.append(Spacer(1, 12))

        story.append(Paragraph("Remediation Checklist", ParagraphStyle('GreenHeading', parent=section_heading, textColor=colors.HexColor('#10b981'))))
        story.append(Paragraph((scan_data.get('recommendations', 'Maintain regular security checks.') or 'Maintain regular security checks.').replace('\n', '<br/>'), recommendation_style))
        story.append(Spacer(1, 15))

        # Findings Table Header
        story.append(Paragraph(f"Identified Vulnerability & Compliance Findings ({len(findings)})", section_heading))

        if findings:
            findings_data = [[
                Paragraph("<b>Severity</b>", styles['Normal']),
                Paragraph("<b>Category</b>", styles['Normal']),
                Paragraph("<b>Title & Location</b>", styles['Normal']),
                Paragraph("<b>Description</b>", styles['Normal'])
            ]]
            for f in findings:
                sev = f.get('severity', 'Medium')
                cat = f.get('category', 'security').upper()
                loc = f"{f.get('file_path', 'N/A')}:{f.get('line_number', 1)}"
                title = f.get('title', 'N/A')
                desc = f.get('description', 'N/A')

                findings_data.append([
                    Paragraph(f"<b>{sev}</b>", styles['Normal']),
                    Paragraph(cat, styles['Normal']),
                    Paragraph(f"<b>{title}</b><br/><font color='#4b5563'>{loc}</font>", styles['Normal']),
                    Paragraph(desc, styles['Normal'])
                ])

            findings_table = Table(findings_data, colWidths=[65, 80, 165, 230])
            findings_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e5e7eb')),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#d1d5db')),
                ('PADDING', (0, 0), (-1, -1), 5),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ]))
            story.append(findings_table)
        else:
            story.append(Paragraph("No vulnerability findings detected! Code is fully safe.", body_style))

        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer

    @staticmethod
    def generate_html_report(scan_data: Dict[str, Any], repository_data: Dict[str, Any], findings: List[Dict[str, Any]]) -> str:
        finding_rows = ""
        category_counts = {"security": 0, "secret": 0, "dependency": 0, "quality": 0}
        severity_counts = {"Critical": 0, "High": 0, "Medium": 0, "Low": 0, "Info": 0}
        owasp_map = {}

        for f in findings:
            category_counts[f.get("category", "security")] = category_counts.get(f.get("category", "security"), 0) + 1
            severity_counts[f.get("severity", "Medium")] = severity_counts.get(f.get("severity", "Medium"), 0) + 1

            owasp = f.get("owasp_mapping")
            if owasp:
                owasp_map[owasp] = owasp_map.get(owasp, 0) + 1

            sev_color = "red"
            if f.get("severity") == "Critical":
                sev_color = "#ef4444"
            elif f.get("severity") == "High":
                sev_color = "#f97316"
            elif f.get("severity") == "Medium":
                sev_color = "#eab308"
            elif f.get("severity") == "Low":
                sev_color = "#3b82f6"
            else:
                sev_color = "#10b981"

            finding_rows += f"""
            <tr style="border-bottom: 1px solid #1f2937;">
                <td style="padding: 12px; font-weight: bold; color: {sev_color};">{f.get('severity')}</td>
                <td style="padding: 12px; color: #a5b4fc;">{f.get('category').upper()}</td>
                <td style="padding: 12px;">{f.get('title')}</td>
                <td style="padding: 12px; font-family: monospace; font-size: 13px; color: #9ca3af;">
                    {f.get('file_path') or 'N/A'}:{f.get('line_number') or ''}
                </td>
                <td style="padding: 12px; color: #d1d5db;">{f.get('description')}</td>
                <td style="padding: 12px; color: #10b981; font-size: 13px;">{f.get('recommendation') or ''}</td>
            </tr>
            """

        owasp_rows = ""
        for ow, count in owasp_map.items():
            owasp_rows += f"""
            <div style="display: flex; justify-content: space-between; padding: 8px 12px; background-color: #1f2937; border-radius: 6px; margin-bottom: 6px;">
                <span style="font-weight: 500; color: #e0e7ff;">{ow}</span>
                <span style="font-weight: bold; color: #ef4444;">{count} findings</span>
            </div>
            """

        decision_color = "#10b981"
        if scan_data.get("deployment_decision") == "Block Deployment":
            decision_color = "#ef4444"
        elif scan_data.get("deployment_decision") == "Needs Review":
            decision_color = "#f97316"

        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>AgentShield AI - Security Trust Report</title>
    <style>
        body {{
            background-color: #0b0f19;
            color: #f3f4f6;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            margin: 0;
            padding: 40px;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}
        .header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid #1f2937;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }}
        .brand {{
            font-size: 24px;
            font-weight: bold;
            color: #a78bfa;
            text-decoration: none;
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        .grid {{
            display: grid;
            grid-template-columns: 2fr 1fr;
            gap: 30px;
            margin-bottom: 30px;
        }}
        .card {{
            background-color: #111827;
            border: 1px solid #1f2937;
            border-radius: 12px;
            padding: 24px;
        }}
        .score-circle {{
            width: 120px;
            height: 120px;
            border-radius: 50%;
            border: 6px solid #a78bfa;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            margin: 0 auto 15px auto;
        }}
        .score-val {{
            font-size: 32px;
            font-weight: bold;
            color: #f3f4f6;
        }}
        .score-label {{
            font-size: 11px;
            color: #9ca3af;
            text-transform: uppercase;
        }}
        .badge {{
            display: inline-block;
            padding: 6px 12px;
            border-radius: 9999px;
            font-size: 13px;
            font-weight: bold;
            text-transform: uppercase;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }}
        th {{
            background-color: #1f2937;
            color: #a5b4fc;
            text-align: left;
            padding: 12px;
            font-size: 14px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div>
                <a href="#" class="brand">🛡️ AgentShield AI</a>
                <p style="margin: 5px 0 0 0; color: #9ca3af;">Repository Trust & Cybersecurity Platform</p>
            </div>
            <div style="text-align: right;">
                <span class="badge" style="background-color: {decision_color}; color: white;">
                    {scan_data.get("deployment_decision")}
                </span>
                <p style="margin: 5px 0 0 0; font-size: 12px; color: #9ca3af;">
                    Scanned at: {scan_data.get("scanned_at")}
                </p>
            </div>
        </div>

        <div class="grid">
            <div class="card">
                <h3 style="margin-top: 0; color: #a78bfa; border-bottom: 1px solid #1f2937; padding-bottom: 10px;">
                    AI Summary & Overall Repository Health
                </h3>
                <p style="line-height: 1.6; font-size: 15px; color: #d1d5db;">
                    {scan_data.get("ai_summary")}
                </p>

                <h4 style="color: #f87171; margin-bottom: 8px;">Top Identified Risks:</h4>
                <p style="white-space: pre-line; line-height: 1.5; color: #fca5a5; font-size: 14px; background-color: #7f1d1d22; padding: 12px; border-radius: 6px; border-left: 4px solid #ef4444;">
                    {scan_data.get("top_risks") or 'No major risks identified.'}
                </p>

                <h4 style="color: #34d399; margin-bottom: 8px;">Recommended Remediations:</h4>
                <p style="white-space: pre-line; line-height: 1.5; color: #a7f3d0; font-size: 14px; background-color: #064e3b22; padding: 12px; border-radius: 6px; border-left: 4px solid #10b981;">
                    {scan_data.get("recommendations") or 'Maintain regular security audits.'}
                </p>
            </div>

            <div class="card" style="text-align: center; display: flex; flex-direction: column; justify-content: space-between;">
                <div>
                    <h3 style="margin-top: 0; color: #a78bfa; border-bottom: 1px solid #1f2937; padding-bottom: 10px;">
                        Trust Scores
                    </h3>
                    <div class="score-circle">
                        <span class="score-val">{scan_data.get("overall_trust_score")}</span>
                        <span class="score-label">TRUST SCORE</span>
                    </div>
                </div>

                <div style="text-align: left; margin-top: 20px;">
                    <div style="margin-bottom: 10px;">
                        <span style="font-size: 13px; color: #9ca3af;">Security (40%):</span>
                        <div style="background-color: #1f2937; height: 8px; border-radius: 4px; margin-top: 4px; overflow: hidden;">
                            <div style="background-color: #818cf8; width: {scan_data.get('security_score')}%; height: 100%;"></div>
                        </div>
                    </div>
                    <div style="margin-bottom: 10px;">
                        <span style="font-size: 13px; color: #9ca3af;">Secrets (30%):</span>
                        <div style="background-color: #1f2937; height: 8px; border-radius: 4px; margin-top: 4px; overflow: hidden;">
                            <div style="background-color: #a78bfa; width: {scan_data.get('secrets_score')}%; height: 100%;"></div>
                        </div>
                    </div>
                    <div style="margin-bottom: 10px;">
                        <span style="font-size: 13px; color: #9ca3af;">Dependencies (20%):</span>
                        <div style="background-color: #1f2937; height: 8px; border-radius: 4px; margin-top: 4px; overflow: hidden;">
                            <div style="background-color: #f472b6; width: {scan_data.get('dependency_score')}%; height: 100%;"></div>
                        </div>
                    </div>
                    <div>
                        <span style="font-size: 13px; color: #9ca3af;">Code Quality (10%):</span>
                        <div style="background-color: #1f2937; height: 8px; border-radius: 4px; margin-top: 4px; overflow: hidden;">
                            <div style="background-color: #34d399; width: {scan_data.get('code_quality_score')}%; height: 100%;"></div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div class="grid" style="grid-template-columns: 1fr 1fr;">
            <div class="card">
                <h3 style="margin-top: 0; color: #a78bfa; border-bottom: 1px solid #1f2937; padding-bottom: 10px;">
                    Repository Information
                </h3>
                <div style="display: grid; grid-template-columns: 120px 1fr; gap: 8px; font-size: 14px;">
                    <span style="color: #9ca3af;">Repository:</span>
                    <strong style="color: #f3f4f6;">{repository_data.get('full_name')}</strong>

                    <span style="color: #9ca3af;">Default Branch:</span>
                    <span>{repository_data.get('default_branch')}</span>

                    <span style="color: #9ca3af;">Commit SHA:</span>
                    <span style="font-family: monospace; color: #818cf8;">{scan_data.get('commit_sha') or 'N/A'}</span>

                    <span style="color: #9ca3af;">Primary Lang:</span>
                    <span class="badge" style="background-color: #312e81; color: #e0e7ff; padding: 2px 8px; border-radius: 4px; font-size: 12px; text-transform: none; display: inline-block;">
                        {repository_data.get('language') or 'Auto-Detected'}
                    </span>
                </div>
            </div>

            <div class="card">
                <h3 style="margin-top: 0; color: #a78bfa; border-bottom: 1px solid #1f2937; padding-bottom: 10px;">
                    OWASP Top 10 Mapping
                </h3>
                {owasp_rows if owasp_rows else '<p style="color: #9ca3af; font-size: 14px;">No OWASP vulnerabilities found.</p>'}
            </div>
        </div>

        <div class="card" style="margin-top: 30px;">
            <h3 style="margin-top: 0; color: #a78bfa; border-bottom: 1px solid #1f2937; padding-bottom: 10px;">
                Identified Security Findings ({len(findings)})
            </h3>
            <div style="overflow-x: auto;">
                <table>
                    <thead>
                        <tr>
                            <th>Severity</th>
                            <th>Category</th>
                            <th>Title</th>
                            <th>Location</th>
                            <th>Description</th>
                            <th>Remediation Action</th>
                        </tr>
                    </thead>
                    <tbody>
                        {finding_rows if finding_rows else '<tr><td colspan="6" style="text-align: center; color: #9ca3af; padding: 20px;">No findings or leaks detected! Your repository is fully compliant.</td></tr>'}
                    </tbody>
                </table>
            </div>
        </div>

        <footer style="margin-top: 50px; text-align: center; color: #4b5563; font-size: 12px; border-top: 1px solid #1f2937; padding-top: 20px;">
            🛡️ Generated automatically by <strong>AgentShield AI Repository Trust Platform</strong>. All rights reserved.
        </footer>
    </div>
</body>
</html>
"""
        return html
