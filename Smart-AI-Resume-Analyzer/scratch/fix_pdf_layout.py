
import os
import re

file_path = r"c:\Users\VISHAL\Desktop\resume-analyzer-ai\Smart-AI-Resume-Analyzer\utils\ai_resume_analyzer.py"

with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Search for the content and replace it
start_line = -1
end_line = -1

for i, line in enumerate(lines):
    if "info_data = [" in line and i > 600:
        start_line = i
        # Find the end of the block
        for j in range(i, i + 20):
            if "content.append(summary_card)" in lines[j]:
                end_line = j
                break
        if end_line != -1:
            break

if start_line != -1 and end_line != -1:
    new_content = [
        '            card_info_data = [\n',
        '                [\n',
        '                    Paragraph(f"<b>Candidate:</b> {candidate_name}", normal_style),\n',
        '                    Paragraph(f"<b>Analysis performed by:</b> {model_used}", normal_style)\n',
        '                ],\n',
        '                [\n',
        '                    Paragraph(f"<b>Target Role:</b> {job_role if job_role else \'Not specified\'}", normal_style),\n',
        '                    Paragraph(f"<b>Overall Score:</b> {resume_score}/100", normal_style)\n',
        '                ]\n',
        '            ]\n',
        '            \n',
        '            card_info_table = Table(card_info_data, colWidths=[3.2*inch, 3.2*inch])\n',
        '            card_info_table.setStyle(TableStyle([\n',
        '                (\'VALIGN\', (0, 0), (-1, -1), \'TOP\'),\n',
        '                (\'BOTTOMPADDING\', (0, 0), (-1, -1), 10),\n',
        '                (\'ALIGN\', (0, 0), (-1, -1), \'LEFT\'),\n',
        '            ]))\n',
        '\n',
        '            # Create the Evaluation section elements\n',
        '            evaluation_heading = Paragraph("Resume Evaluation", heading_style)\n',
        '            score_gauge = GaugeChart(width=300, height=180, score=resume_score, max_score=100, label="")\n',
        '            \n',
        '            # Combine everything into a single "Card" box\n',
        '            card_data = [\n',
        '                [card_info_table],\n',
        '                [Spacer(1, 0.15*inch)],\n',
        '                [evaluation_heading],\n',
        '                [Spacer(1, 0.1*inch)],\n',
        '                [score_gauge]\n',
        '            ]\n',
        '            \n',
        '            summary_card = Table(card_data, colWidths=[6.6*inch])\n',
        '            summary_card.setStyle(TableStyle([\n',
        '                (\'BACKGROUND\', (0, 0), (-1, -1), colors.HexColor("#F8FAFC")), # Light Slate background\n',
        '                (\'BOX\', (0, 0), (-1, -1), 1, colors.HexColor("#CBD5E1")),\n',
        '                (\'TOPPADDING\', (0, 0), (-1, -1), 20),\n',
        '                (\'BOTTOMPADDING\', (0, 0), (-1, -1), 15),\n',
        '                (\'LEFTPADDING\', (0, 0), (-1, -1), 15),\n',
        '                (\'RIGHTPADDING\', (0, 0), (-1, -1), 15),\n',
        '                (\'ALIGN\', (0, 0), (-1, -1), \'CENTER\'),\n',
        '                (\'VALIGN\', (0, 0), (-1, -1), \'MIDDLE\'),\n',
        '            ]))\n',
        '            \n'
    ]
    
    # We want to replace from start_line up to (but not including) end_line
    # Actually, lines[start_line] is "            info_data = ["
    # We want to replace everything from the comment before it
    real_start = start_line - 1
    
    lines[real_start:end_line] = new_content
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print(f"Successfully replaced lines {real_start} to {end_line}")
else:
    print(f"Could not find start/end lines: start={start_line}, end={end_line}")
