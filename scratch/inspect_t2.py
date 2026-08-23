import json
with open(r'c:\Users\FUJITSU\Downloads\ai-riser\notebooks\presentation_analyst.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)
for idx in range(20, 36):
    cell = nb['cells'][idx]
    print(f"=== Cell {idx} ({cell['cell_type']}) ===")
    print("".join(cell['source']))
    print()
