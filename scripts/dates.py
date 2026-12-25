import json
from datetime import date, timedelta
from pathlib import Path
from lunar_python import Solar

ROOT = Path(__file__).resolve().parents[1]

def read(name):
    return json.loads((ROOT/'data'/f'{name}.json').read_text(encoding='utf8'))

def lunar(d):
    return Solar.fromYmd(d.year,d.month,d.day).getLunar()

def dates(y, optional=False, draft=False):
    rules = read('events')
    plan = {'off': [], 'work': []} if draft else read(y)
    status = {}
    def mark(key, value):
        date(y,int(key[:2]),int(key[2:]))
        if key in status:
            raise ValueError('休班日期重复 '+key)
        status[key] = value
    for m,a,b in plan['off']:
        if a>b:
            raise ValueError('休假区间倒置')
        for day in range(a,b+1):
            mark(f'{m:02}{day:02}','休')
    for key in plan['work']:
        mark(key,'班')
    d = date(y,1,1)
    now = lunar(d)
    while d.year == y:
        tomorrow = d+timedelta(days=1)
        nxt = lunar(tomorrow)
        key = d.strftime('%m%d')
        lk = f'{now.getMonth():02}{now.getDay():02}'
        term = now.getJieQi()
        mon = now.getMonthInChinese()+'月'
        label = mon if now.getDay()==1 else (mon if d.day==1 else '')+now.getDayInChinese()
        events = [rules['lunar'].get(lk)]
        if nxt.getMonth()==1 and nxt.getDay()==1:
            events.append('除夕')
        if nxt.getJieQi()=='清明':
            events.append('寒食节')
        events += ['清明节' if term=='清明' else term, rules['solar'].get(key),plan.get('extra',{}).get(key)]
        for m,n,w,name in rules['moving']:
            if (d.month,(d.day-1)//7+1,d.isoweekday())==(m,n,w):
                events.append(name)
        if optional:
            events += [rules['optional_solar'].get(key),rules['optional_lunar'].get(lk)]
        names = list(dict.fromkeys(s for group in events if group for s in group.split('|')))
        if key=='0408':
            names.sort(key=lambda s:s!='白艾莉生日')
        yield dict(date=d.isoformat(),week=d.isoweekday(),lunar=label,term=term,
                   status=status.get(key,''),events='|'.join(names))
        now,d = nxt,tomorrow
