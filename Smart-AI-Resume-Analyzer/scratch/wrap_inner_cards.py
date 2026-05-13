import re

with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

def wrap_section(start_marker, end_marker, container_key, lines):
    start_idx = -1
    for i, line in enumerate(lines):
        if start_marker in line:
            start_idx = i
            break
            
    if start_idx == -1:
        print(f"Start marker not found: {start_marker}")
        return lines

    end_idx = -1
    for i in range(start_idx, len(lines)):
        if end_marker in lines[i]:
            end_idx = i
            break

    if end_idx == -1:
        print(f"End marker not found after start {start_idx}: {end_marker}")
        return lines

    # Determine indentation of the start marker
    indent = lines[start_idx][:len(lines[start_idx]) - len(lines[start_idx].lstrip())]
    
    # Insert container
    lines.insert(start_idx, f"{indent}with st.container(key=\"{container_key}\"):\n")
    
    # Indent the block
    for i in range(start_idx + 1, end_idx + 2):
        # Only indent if it's not a completely empty line or if we want to preserve string blocks, 
        # but four spaces is safe for most code.
        # Need to be careful with multi-line strings. It's safer to just prepend 4 spaces.
        if lines[i].strip() == '':
            lines[i] = '    \n'
        else:
            lines[i] = '    ' + lines[i]

    print(f"Wrapped {container_key} from {start_idx} to {end_idx}")
    return lines

lines = wrap_section('# ATS Score Card with circular progress', 'st.markdown("</div>", unsafe_allow_html=True)', 'inner_card_ats', lines)
lines = wrap_section('# Skills Match Card', 'st.markdown("</div>", unsafe_allow_html=True)', 'inner_card_skills', lines)
lines = wrap_section('# Format Score Card', 'st.markdown("</div>", unsafe_allow_html=True)', 'inner_card_format', lines)
lines = wrap_section('# Suggestions Card with improved UI', 'st.markdown("</div>", unsafe_allow_html=True)', 'inner_card_suggestions', lines)

with open('app.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)
