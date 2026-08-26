import json
with open(r'c:\Users\FUJITSU\Downloads\ai-riser\notebooks\presentation_analyst_v2.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)
for idx, cell in enumerate(nb['cells']):
    ctype = cell['cell_type']
    slen = len(cell['source'])
    first_line = ''.join(cell['source'][:1]).strip()
    print(f"{idx}: {ctype} - {slen} lines - \"{first_line[:50]}\"")
