"""Validate the offline Alice reference set."""
import json
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[1]/'references/alice_fanart'
base = root/'refs/alice'
persona = json.loads((base/'persona.json').read_text(encoding='utf8'))
items = sorted((base/'wardrobe').glob('wardrobe_*.png'))
if len(items)!=16 or persona['name']!='白艾莉' or not (root/'LICENSE').is_file():
    raise SystemExit('素材或许可缺失')
for path in [base/'ref_sheets/ref_sheet_alice.jpg', *items]:
    with Image.open(path) as im:
        im.load()
        print(path.name, im.size)
