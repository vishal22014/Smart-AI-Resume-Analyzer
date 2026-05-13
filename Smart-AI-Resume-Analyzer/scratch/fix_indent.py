import sys

def wrap_and_indent():
    with open('app.py', 'r', encoding='utf-8') as f:
        lines = f.readlines()

    start_idx = -1
    for i, line in enumerate(lines):
        if "Create a modern styled header for the report" in line:
            start_idx = i
            break
            
    end_idx = -1
    for i in range(start_idx, len(lines)):
        if "Create a PDF report" in lines[i]:
            end_idx = i
            break
            
    if start_idx == -1 or end_idx == -1:
        print(f"Failed to find indices: start_idx={start_idx}, end_idx={end_idx}")
        return

    indent_spaces = "                                    " # 36 spaces

    new_lines = []
    new_lines.extend(lines[:start_idx])
    new_lines.append(f'{indent_spaces}with st.container(key="ai_report_wrapper"):\n')
    
    for i in range(start_idx, end_idx):
        line = lines[i]
        if line.strip() == "":
            new_lines.append("\n")
        else:
            new_lines.append("    " + line)
            
    new_lines.extend(lines[end_idx:])
    
    with open('app.py', 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
    print(f"Successfully wrapped lines {start_idx} to {end_idx}")

wrap_and_indent()
