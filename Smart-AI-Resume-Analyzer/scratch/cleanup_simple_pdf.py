
import os

file_path = r"c:\Users\VISHAL\Desktop\resume-analyzer-ai\Smart-AI-Resume-Analyzer\utils\ai_resume_analyzer.py"

with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find the legacy block in simple_generate_pdf_report
# It starts with "# Add model used information with proper spacing"
# and ends after "content.append(Spacer(1, 0.25*inch))" before Executive Summary
target_start = -1
target_end = -1
for i, line in enumerate(lines):
    if "# Add model used information with proper spacing" in line and i > 1200:
        target_start = i
        # Find the end
        for j in range(i, i + 100):
            if "content.append(Paragraph(\"Executive Summary\", heading_style))" in lines[j]:
                target_end = j
                break
        if target_end != -1:
            break

if target_start != -1 and target_end != -1:
    print(f"Removing legacy block from simple_generate_pdf_report: {target_start} to {target_end}")
    del lines[target_start:target_end]
else:
    print(f"Could not find legacy block in simple_generate_pdf_report: start={target_start}, end={target_end}")

with open(file_path, 'w', encoding='utf-8') as f:
    f.writelines(lines)
