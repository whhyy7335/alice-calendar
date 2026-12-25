import sys,unittest
from pathlib import Path
from xml.etree import ElementTree
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from dates import dates,read
from render import SIZES,page,raster

class Calendar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=list(dates(2027))
        cls.days={r['date'][5:].replace('-',''):r for r in cls.rows}

    def test_hko(self):
        self.assertEqual(len(self.days),365)
        self.assertEqual([k for k,r in self.days.items() if r['term']],
          '0105 0120 0204 0219 0306 0321 0405 0420 0506 0521 0606 0621 0707 0723 0808 0823 0908 0923 1008 1023 1107 1122 1207 1222'.split())
        self.assertEqual([k for k,r in self.days.items() if r['lunar'].endswith('月')],
          '0108 0206 0308 0407 0506 0605 0704 0802 0901 0930 1029 1128 1228'.split())

    def test_holidays(self):
        self.assertEqual([k for k,r in self.days.items() if r['status']=='班'],
                         '0131 0214 0508 0926 1009'.split())
        self.assertEqual(sum(r['status']=='休' for r in self.rows),29)
        for k,s in zip('0205 0206 0408 0509 0512 0609 0620 0915 1101 1125'.split(),
                       '除夕 春节 白艾莉生日 母亲节 全国防灾减灾日|国际护士节 端午节 父亲节 中秋节 万圣节 感恩节'.split()):
            self.assertIn(s,self.days[k]['events'])
        self.assertEqual(self.days['0408']['lunar'],'初二')

    def test_draft(self):
        a=list(dates(2028,draft=True))
        self.assertEqual(len(a),366)
        self.assertFalse(any(r['status'] for r in a))

    def test_layouts(self):
        themes=read('themes')
        self.assertEqual(len(set(t['color'] for t in themes)),12)
        for i,t in enumerate(themes,1):
            rows=[r for k,r in self.days.items() if int(k[:2])==i]
            for layout in SIZES:
                svg=page(rows,t,layout,voice='今天 & 明天',aside='悄悄话')
                ElementTree.fromstring(svg)
                self.assertEqual("<circle" in svg,layout=="card")
                self.assertEqual(t["name"] in svg,layout=="card")
                self.assertEqual("2027   /" in svg,layout=="card")
                self.assertEqual('<polygon' in svg,i==4 and layout!='card')
        self.assertEqual(raster(page(rows,t,'preview')).size,(1080,1440))
