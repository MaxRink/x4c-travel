import csv,itertools,unittest,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from reference.radio import allowance,window,session,latest_check,preview
from scripts.power import integrate

class TestRadio(unittest.TestCase):
    def auto(self,**change):
        return window(**dict(dict(battery=15,travel=True,now=100000,remaining=.2,estimate=.2),**change))
    def test_idle(self):
        self.assertEqual(window(battery=100),0)
        self.assertEqual(self.auto(),4)
        for override in (dict(travel=False),dict(normal_wake=False),dict(busy=True),
                         dict(battery=14),dict(battery=None),dict(now=None),
                         dict(misses=2),dict(estimate=None),dict(remaining=.19),
                         dict(estimate=0),dict(attempts=[100001])):
            self.assertEqual(self.auto(**override),0)
    def test_rolling(self):
        self.assertEqual(self.auto(attempts=[98201]),0)
        self.assertEqual(self.auto(attempts=[98200]),4)
        self.assertEqual(self.auto(attempts=[13601,50000,60000,70000]),0)
        self.assertEqual(self.auto(attempts=[13600,50000,60000,70000]),4)
    def test_manual(self):
        self.assertEqual(self.auto(manual=True,battery=5,misses=2),20)
        self.assertEqual(self.auto(manual=True,battery=4),0)
        self.assertEqual(self.auto(manual=True,busy=True),0)
    def test_end(self):
        self.assertEqual(session(59,4),'continue')
        for e,i in [(60,0),(7,5),(3,4),(-1,0)]:self.assertEqual(session(e,i),'close')
        for kw in [dict(committed=True),dict(cancelled=True),dict(connected=False)]:
            self.assertEqual(session(1,1,**kw),'close')
    def test_keepalive(self):
        event=dict(subject='a',at=65,verified=True,kind='user-confirmed-online')
        self.assertEqual(latest_check('a',30,event,100),65)
        for c in [dict(kind='commit'),dict(kind='contact'),dict(kind='heartbeat'),
                  dict(verified=False),dict(subject='b'),dict(at=29),dict(at=101)]:
            self.assertEqual(latest_check('a',30,{**event,**c},100),30)
        self.assertIsNone(latest_check('a',30,event,29))
    def test_preview(self):
        keys='test_build isolated active same_binding current awake original test_label'.split()
        for bits in itertools.product((True,False),repeat=len(keys)):
            d=dict(zip(keys,bits))
            for age in [-1,0,14.9,15]:
                self.assertEqual(preview(age=age,**d)=='test-only',all(bits) and 0<=age<15)
    def test_allowance(self):
        self.assertAlmostEqual(allowance(30),736/420)
        self.assertAlmostEqual(allowance(35),736/21-35)
        self.assertEqual(allowance(40),0)
        with self.assertRaises(ValueError):allowance(float('nan'))
    def test_csv(self):
        with (R/'fixtures/power-example.csv').open() as f:rows=list(csv.DictReader(f))
        self.assertAlmostEqual(sum(integrate(rows).values()),(200+540+100+.2*86389)/3600)
        for case in [rows[:-1],rows[1:],rows+rows,[dict(rows[0],mean_mA='nan')]+rows[1:]]:
            with self.assertRaises(ValueError):integrate(case)
