import csv
import json
import os

def process_csv(file_path):
    entities = []
    with open(file_path, mode='r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames:
            reader.fieldnames = [name.strip() for name in reader.fieldnames]
        
        for row in reader:
            name = row.get('사고명', '').strip()
            if not name:
                continue
            
            observations = [
                f"발생일시: {row.get('발생일시', '')}",
                f"사고경위: {row.get('사고경위', '').strip()}",
                f"사고원인: {row.get('사고원인', '').strip()}",
                f"구체적 사고원인: {row.get('구체적 사고원인', '').strip()}",
                f"재발방지대책: {row.get('재발방지대책', '').strip()}",
                f"장소: {row.get('시도', '')} {row.get('군구', '')} ({row.get('사고 장소', '')})",
                f"인적사고: {row.get('인적사고', '')}",
                f"사망자(내/외): {row.get('사망자수 : 내국인', '0')}/{row.get('사망자수 : 외국인', '0')}",
                f"부상자(내/외): {row.get('부상자수 : 내국인', '0')}/{row.get('부상자수 : 외국인', '0')}"
            ]
            
            entities.append({
                "name": name,
                "entityType": "AccidentCase",
                "observations": [o for o in observations if o.split(": ")[1].strip()]
            })
    return entities

all_entities = []
for file in ['1월달사고사례.csv', '2월달사고사례.csv']:
    path = os.path.join(r'c:\Users\stars\Desktop\건설ai2', file)
    if os.path.exists(path):
        all_entities.extend(process_csv(path))

with open(os.path.join(r'c:\Users\stars\Desktop\건설ai2', 'entities.json'), 'w', encoding='utf-8') as f:
    json.dump(all_entities, f, ensure_ascii=False, indent=2)

print("Entities saved to entities.json")
