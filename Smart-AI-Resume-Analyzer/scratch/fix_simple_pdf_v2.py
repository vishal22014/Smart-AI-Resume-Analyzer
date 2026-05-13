
import os

file_path = r"c:\Users\VISHAL\Desktop\resume-analyzer-ai\Smart-AI-Resume-Analyzer\utils\ai_resume_analyzer.py"

with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find simple_generate_pdf_report start
start_idx = -1
for i, line in enumerate(lines):
    if "def simple_generate_pdf_report" in line:
        start_idx = i
        break

if start_idx != -1:
    # We want to replace from "content = []" up to where "Detailed Analysis" starts
    # Find "content = []"
    content_idx = -1
    for i in range(start_idx, start_idx + 200):
        if "content = []" in lines[i]:
            content_idx = i
            break
            
    # Find "Detailed Analysis" heading append
    detailed_idx = -1
    for i in range(content_idx, content_idx + 300):
        if 'Paragraph("Detailed Analysis", heading_style)' in lines[i]:
            detailed_idx = i
            break
            
    if content_idx != -1 and detailed_idx != -1:
        # Build the replacement content for the summary part
        new_summary_logic = [
            '            content = []\n',
            '            \n',
            '            # Extract scores early\n',
            '            analysis_text = analysis_result.get("full_response", "")\n',
            '            if not analysis_text: analysis_text = analysis_result.get("analysis", "")\n',
            '            resume_score = analysis_result.get("score", 0)\n',
            '            if resume_score == 0: resume_score = analysis_result.get("resume_score", 0)\n',
            '            resume_score = int(resume_score) if resume_score else 0\n',
            '            resume_score = max(0, min(resume_score, 100))\n',
            '            model_used = analysis_result.get("model_used", "AI Analysis")\n',
            '            \n',
            '            # Format candidate name\n',
            '            if not candidate_name or candidate_name.lower() == "candidate":\n',
            '                candidate_name = "Candidate Profile"\n',
            '\n',
            '            # Card Info Grid\n',
            '            card_info_data = [\n',
            '                [Paragraph(f"<b>Candidate:</b> {candidate_name}", normal_style), Paragraph(f"<b>Analysis by:</b> {model_used}", normal_style)],\n',
            '                [Paragraph(f"<b>Target Role:</b> {job_role if job_role else \'Not specified\'}", normal_style), Paragraph(f"<b>Overall Score:</b> {resume_score}/100", normal_style)]\n',
            '            ]\n',
            '            card_info_table = Table(card_info_data, colWidths=[3.2*inch, 3.2*inch])\n',
            '            card_info_table.setStyle(TableStyle([(\'VALIGN\', (0,0), (-1,-1), \'TOP\'), (\'ALIGN\', (0,0), (-1,-1), \'LEFT\')]))\n',
            '\n',
            '            # Score Gauge (Simple version for fallback)\n',
            '            evaluation_heading = Paragraph("Resume Evaluation", heading_style)\n',
            '            score_gauge = SimpleGaugeChart(score=resume_score, width=300, height=180, label="")\n',
            '\n',
            '            card_data = [[card_info_table], [Spacer(1, 0.15*inch)], [evaluation_heading], [Spacer(1, 0.1*inch)], [score_gauge]]\n',
            '            summary_card = Table(card_data, colWidths=[6.6*inch])\n',
            '            summary_card.setStyle(TableStyle([\n',
            '                (\'BACKGROUND\', (0,0), (-1,-1), colors.HexColor("#F8FAFC")), \n',
            '                (\'BOX\', (0,0), (-1,-1), 1, colors.HexColor("#CBD5E1")), \n',
            '                (\'TOPPADDING\', (0,0), (-1,-1), 15), (\'BOTTOMPADDING\', (0,0), (-1,-1), 15), \n',
            '                (\'ALIGN\', (0,0), (-1,-1), \'CENTER\'), (\'VALIGN\', (0,0), (-1,-1), \'MIDDLE\')\n',
            '            ]))\n',
            '\n',
            '            content.append(summary_card)\n',
            '            content.append(Spacer(1, 0.3*inch))\n',
            '            \n'
        ]
        
        # We also need to extract strengths/weaknesses because they are used later in simple_generate_pdf_report
        # But they are already extracted in the legacy code part we are about to delete or keep?
        # Let's keep the extraction but delete the presentation part that we've replaced.
        
        # Wait, I'll just replace everything between content_idx and detailed_idx with a clean version.
        pass

with open(file_path, 'w', encoding='utf-8') as f:
    f.writelines(lines)
