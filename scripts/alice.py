import argparse,csv,json,zipfile
from pathlib import Path
from PIL import Image
from dates import read,dates
from render import SIZES,page,raster

def main():
    p=argparse.ArgumentParser(description='白艾莉的十二种颜色')
    p.add_argument('month',type=int,nargs='?',choices=range(1,13))
    p.add_argument('--year',type=int,default=2027)
    p.add_argument('--layout',choices=SIZES,default='preview')
    p.add_argument('--art',type=Path)
    p.add_argument('--out',type=Path,default=Path('output'))
    p.add_argument('--copy',type=Path)
    p.add_argument('--formats',nargs='+',choices=['svg','png','jpg','webp','pdf'],default=['png','svg'])
    for opt in ('draft','optional','dates-only','brief','zip'):
        p.add_argument('--'+opt,action='store_true')
    a=p.parse_args()
    themes=read('themes')
    months=[a.month] if a.month else range(1,13)
    if a.brief:
        for m in months:
            print(m,themes[m-1])
        return
    if a.art and not a.month and not a.art.is_dir():
        p.error('全年请提供目录')
    rows=list(dates(a.year,a.optional,a.draft))
    copy=json.loads(a.copy.read_text(encoding='utf8')) if a.copy else {}
    dest=a.out
    dest.mkdir(parents=True,exist_ok=False)
    with (dest/'dates.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    (dest/'dates.json').write_text(json.dumps(dict(draft=a.draft,days=rows),ensure_ascii=False,indent=2),encoding='utf8')
    if a.dates_only:
        return
    sheet=Image.new('RGB',(1080,1920),'#FAFAF7')
    for m in months:
        key=f'{m:02}'
        subset=[r for r in rows if r['date'][5:7]==key]
        art=a.art
        if art and art.is_dir():
            art=art/(key+'.png')
        svg=page(subset,themes[m-1],a.layout,art,draft=a.draft,**copy.get(key,{}))
        base=dest/f'Alice-{a.year}-{key}'
        if 'svg' in a.formats:
            base.with_suffix('.svg').write_text(svg,encoding='utf8')
        if set(a.formats)-{'svg'} or not a.month:
            image=raster(svg)
            for fmt in set(a.formats)-{'svg'}:
                image.save(base.with_suffix('.'+fmt),quality=95,dpi=(300,300))
            if not a.month:
                image.thumbnail((350,470))
                sheet.paste(image,((m-1)%3*360+180-image.width//2,(m-1)//3*480+240-image.height//2))
    if not a.month:
        sheet.save(dest/'Overview.png')
    if a.zip:
        with zipfile.ZipFile(str(dest)+'.zip','x',zipfile.ZIP_DEFLATED) as z:
            for path in sorted(dest.iterdir()):
                z.write(path,path.name)

if __name__=='__main__':
    main()
