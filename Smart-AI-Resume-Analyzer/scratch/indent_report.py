with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

start_idx = -1
end_idx = -1
for i, line in enumerate(lines):
    if 'col1, col2 = st.columns(2)' in line and 820 < i < 840:
        start_idx = i
    if 'st.markdown("</div>", unsafe_allow_html=True)' in line and 970 < i < 990:
        end_idx = i

if start_idx != -1 and end_idx != -1:
    indent = lines[start_idx][:len(lines[start_idx]) - len(lines[start_idx].lstrip())]
    lines.insert(start_idx, indent + 'with st.container(key="report_wrapper"):\n')
    # we added a line, so end_idx increases by 1
    end_idx += 1
    for i in range(start_idx + 1, end_idx + 1):
        if lines[i].strip() or "'''" in lines[i] or '"""' in lines[i]:
            lines[i] = '    ' + lines[i]
            
    with open('app.py', 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print('Modified app.py successfully')
else:
    print(f'Failed to find indices: {start_idx}, {end_idx}')
