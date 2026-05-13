
import os

file_path = r"c:\Users\VISHAL\Desktop\resume-analyzer-ai\Smart-AI-Resume-Analyzer\utils\ai_resume_analyzer.py"

with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find simple_generate_pdf_report
simple_start = -1
for i, line in enumerate(lines):
    if "def simple_generate_pdf_report" in line:
        simple_start = i
        break

if simple_start != -1:
    print(f"Found simple_generate_pdf_report at line {simple_start}")
    
    # 1. Move extraction logic to the top
    # 2. Add card definition
    # 3. Remove old blocks
    
    # Let's find the content = [] line
    content_line = -1
    for i in range(simple_start, simple_start + 100):
        if "content = []" in lines[i]:
            content_line = i
            break
            
    if content_line != -1:
        new_logic = [
            '            # Extract scores and model info early for the header card\n',
            '            analysis_text = analysis_result.get("full_response", "")\n',
            '            resume_score = analysis_result.get("score", 0)\n',
            '            if resume_score == 0:\n',
            '                resume_score = analysis_result.get("resume_score", 0)\n',
            '                if resume_score == 0 and "Resume Score:" in analysis_text:\n',
            '                    import re\n',
            '                    score_match = re.search(r\'Resume Score:\\s*(\\d{1,3})/100\', analysis_text)\n',
            '                    if score_match:\n',
            '                        resume_score = int(score_match.group(1))\n',
            '                    else:\n',
            '                        score_match = re.search(r\'\\bResume Score:\\s*(\\d{1,3})\\b\', analysis_text)\n',
            '                        if score_match:\n',
            '                            resume_score = int(score_match.group(1))\n',
            '            resume_score = int(resume_score) if resume_score else 0\n',
            '            resume_score = max(0, min(resume_score, 100))\n',
            '            model_used = analysis_result.get("model_used", "Google Gemini")\n',
            '            \n',
            '            # Format candidate name\n',
            '            if not candidate_name or candidate_name.lower() == "candidate" or candidate_name.strip() == "":\n',
            '                import random\n',
            '                candidate_name = f"Candidate_{random.randint(1000, 9999)}"\n',
            '\n',
            '            # Prepare the 4 key info points in a grid layout (2x2)\n',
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
            '            ]))\n'
        ]
        
        # Insert after content = []
        lines[content_line + 1:content_line + 1] = new_logic
        
        # Now we need to REMOVE the old info_table and model_used blocks in THIS function too
        # They were replaced by content.append(summary_card) earlier by the global replace
        # But we should remove the logic that created info_table
        
        # We'll search for "info_data = [" again inside this function
        # and remove until we find "content.append(summary_card)"
        pass

with open(file_path, 'w', encoding='utf-8') as f:
    f.writelines(lines)
