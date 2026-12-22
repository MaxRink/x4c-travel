import csv, json, itertools, unittest, sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from reference.policy import view, reminder, classify_update, next_action, candidates
def data(path): return json.loads((R/path).read_text())
def rows(path):
    with (R/path).open() as f: return list(csv.DictReader(f,delimiter='|'))

class TestKit(unittest.TestCase):
    def test_examples(self):
        for kind,flags,expected in data('fixtures/display.json'):
            self.assertEqual(view(kind,**flags),expected)
    def test_never_persistent(self):
        for kind in ['boarding','event','request','voucher','interrail-mobile','bonus-proof','rotating','payer','unknown']:
            for flags in itertools.product((False,True),repeat=5):
                d=dict(zip(('reviewed','opted','eligible','permitted','pilot'),flags))
                self.assertEqual(view(kind,sleeping=True,**d),'neutral')
    def test_persistent_conditions(self):
        for bits in itertools.product((False,True),repeat=6):
            args=dict(zip(('reviewed','opted','eligible','permitted','time_ok','expired'),bits))
            expect='personal-id' if all(bits[:5]) and not bits[5] else 'neutral'
            self.assertEqual(view('personal-id',sleeping=True,**args),expect)
    def test_hours(self):
        self.assertEqual([reminder(x) for x in [None,-1,0,17.99,18,23.99,24,72]],
                         ['open-online','open-online','last-checked','last-checked','remind-soon','remind-soon','open-online','open-online'])
    def test_reissue(self):
        a=data('fixtures/flight.json')
        for change,e in [({},'noop'),({'holder':'t2'},'separate'),({'seat':'07C'},'review'),({'rev':1},'reject'),({'rev':5,'seat':'05C'},'replace'),({'rev':5,'issued':False},'review'),({'origin':''},'review'),({'service':'train1'},'separate')]:
            self.assertEqual(classify_update(a,{**a,**change}),e)
    def test_shutter(self):
        for bits in itertools.product((False,True),repeat=5):
            self.assertEqual(next_action(*bits)=='trigger',all(bits[:4]) and not bits[4])
    def test_independence(self):
        p=rows('spec/payments.psv')
        self.assertEqual(len({t['id'] for t in p}),len(p))
        self.assertEqual({x['class'] for x in p},set('ABCDE'))
        for t in p:
            self.assertTrue(all(t.values()) and None not in t)
            for ref in t['proof'].split(): self.assertIn(ref,data('spec/sources.json'))
        self.assertEqual([x['id'] for x in candidates(p,'spend')][:2],['CARD','CASH'])
        self.assertNotIn('PAYERCODE',[x['id'] for x in candidates(p,'spend')])
        self.assertTrue(all(x['class'] in 'AB' for x in candidates(p,'spend',False,False,False)))
        self.assertFalse(candidates(p,'receive',False,False,False))
    def test_sequence(self):
        seen=set()
        ancestry={}
        for row in rows('work/tasks.psv'):
            self.assertNotIn(None,row)
            self.assertTrue(all(row.values()))
            self.assertNotIn(row['id'],seen)
            self.assertIn(row['scope'],['kit','cp','fur','lab','desk','android'])
            self.assertTrue(set(row['needs'].split())-{'-'}<=seen)
            for page in row['pages'].split(): self.assertIn(page,data('spec/chapters.json'))
            for ref in row['reuse'].split(): self.assertIn(ref,data('spec/sources.json'))
            self.assertTrue((R/'work'/(row['id']+'.md')).exists())
            deps=set(row['needs'].split())-{'-'}
            ancestry[row['id']]=deps.union(*(ancestry[d] for d in deps))
            self.assertIn('Prerequisites '+row['needs']+'\n',(R/'work'/(row['id']+'.md')).read_text())
            seen.add(row['id'])
        self.assertEqual(ancestry['W31'],seen-{'W14','W15','W31','W32'})
        self.assertEqual(ancestry['W32'],seen-{'W14','W15','W32'})
        self.assertEqual(seen,{'W%02d'%i for i in range(1,41)})
if __name__=='__main__': unittest.main()

