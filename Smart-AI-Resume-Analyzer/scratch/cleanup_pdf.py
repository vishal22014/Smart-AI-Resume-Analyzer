
import os

file_path = r"c:\Users\VISHAL\Desktop\resume-analyzer-ai\Smart-AI-Resume-Analyzer\utils\ai_resume_analyzer.py"

with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# --- Part 1: Clean up generate_pdf_report ---
# Find the redundant score extraction block (lines 758-802 approx)
target_start = -1
target_end = -1
for i, line in enumerate(lines):
    if "# Extract scores" in line and i > 700 and i < 800:
        target_start = i
        # Find the end of this legacy block
        for j in range(i, i + 50):
            if "content.append(Spacer(1, 0.25*inch))" in lines[j] and j > i + 10:
                target_end = j + 1
                break
        if target_end != -1:
            break

if target_start != -1 and target_end != -1:
    print(f"Removing legacy block from generate_pdf_report: {target_start} to {target_end}")
    del lines[target_start:target_end]
else:
    print(f"Could not find legacy block in generate_pdf_report: start={target_start}, end={target_end}")

# --- Part 2: Fix simple_generate_pdf_report ---
# This function starts around line 1300+
simple_start = -1
for i, line in enumerate(lines):
    if "def simple_generate_pdf_report" in line:
        simple_start = i
        break

if simple_start != -1:
    # Find the extraction, header, and gauge blocks in simple_generate_pdf_report
    # Similar to what we did for the main function
    s_score_start = -1
    for i in range(simple_start, simple_start + 200):
        if "# Extract scores" in lines[i]:
            s_score_start = i
            break
    
    if s_score_start != -1:
        # 1. Move score extraction to the top of the function
        # Actually, let's just rewrite the whole header of the function
        pass

with open(file_path, 'w', encoding='utf-8') as f:
    f.writelines(lines)
