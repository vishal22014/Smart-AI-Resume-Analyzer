import sys

def wrap_and_indent():
    with open('app.py', 'r', encoding='utf-8') as f:
        lines = f.readlines()

    # Find the start line (1196 in current state, around "Create a modern styled header")
    start_idx = -1
    for i, line in enumerate(lines):
        if "# Create a modern styled header for the report" in line:
            start_idx = i
            break
            
    # Find the end line (after displaying the formatted analysis)
    end_idx = -1
    for i in range(start_idx, len(lines)):
        if "# Create a PDF report" in line:
            end_idx = i
            break
            
    if start_idx == -1 or end_idx == -1:
        print("Could not find start or end index.")
        return

    indent_spaces = "                                    " # 36 spaces

    new_lines = []
    new_lines.extend(lines[:start_idx])
    new_lines.append(f'{indent_spaces}with st.container(key="ai_report_wrapper"):\n')
    
    for line in lines[start_idx:end_idx]:
        if line.strip() == "":
            new_lines.append(line)
        else:
            new_lines.append("    " + line)
            
    new_lines.extend(lines[end_idx:])
    
    with open('app.py', 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
    print(f"Successfully wrapped lines {start_idx} to {end_idx}")

wrap_and_indent()
