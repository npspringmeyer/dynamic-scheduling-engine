import unittest
from scheduler.core import parse, topological, critical_path, schedule, validate, solve
from scheduler.generate import generate

def fixture():
    return {'horizon':10,'capacities':{'r':1},'calendars':{'c':list(range(10))},'tasks':[{'id':'A','project':'P1','duration':2,'predecessors':[],'demands':{'r':1},'calendar':'c'},{'id':'B','project':'P2','duration':3,'predecessors':['A'],'demands':{'r':1},'calendar':'c'},{'id':'C','project':'P2','duration':1,'predecessors':[],'demands':{'r':1},'calendar':'c'}]}

class TestCore(unittest.TestCase):
    def test_known(self):
        p=parse(fixture()); self.assertEqual(schedule(p),{'A':0,'B':2,'C':5}); self.assertEqual(solve(p)['makespan'],6); self.assertEqual(critical_path(p)['lower_bound'],5); self.assertEqual(critical_path(p)['tasks']['C']['slack'],4)
    def test_cycle(self):
        f=fixture(); f['tasks'][0]['predecessors']=['B']; self.assertRaisesRegex(ValueError,'cycle',parse,f)
    def test_unknown_dependency(self):
        f=fixture(); f['tasks'][0]['predecessors']=['Z']; self.assertRaisesRegex(ValueError,'Unknown predecessor',parse,f)
    def test_duplicate(self):
        f=fixture(); f['tasks'].append(f['tasks'][0]); self.assertRaisesRegex(ValueError,'Duplicate',parse,f)
    def test_validator(self):
        p=parse(fixture()); errors=validate(p,{'A':0,'B':0,'C':0}); self.assertTrue(any('Dependency' in e for e in errors)); self.assertTrue(any('Capacity' in e for e in errors)); self.assertTrue(validate(p,{}))
    def test_calendar(self):
        f=fixture(); f['calendars']['c']=[2,3,4,5,6,7,8,9]; p=parse(f); self.assertEqual(schedule(p)['A'],2); self.assertTrue(any('Calendar' in e for e in validate(p,{'A':0,'B':2,'C':5})))
    def test_invalid_demand(self):
        f=fixture(); f['tasks'][0]['demands']['r']=2; self.assertRaisesRegex(ValueError,'Invalid demand',parse,f)
    def test_horizon_failure(self):
        f=fixture(); f['horizon']=5; f['calendars']['c']=list(range(5)); self.assertRaisesRegex(ValueError,'feasibility unknown',schedule,parse(f))
    def test_determinism(self):
        self.assertEqual(generate(30,42),generate(30,42)); p=parse(generate(30,42)); self.assertEqual(schedule(p),schedule(p))
    def test_seeded_cases(self):
        for seed in range(20):
            with self.subTest(seed=seed):
                p=parse(generate(50,seed)); self.assertEqual(validate(p,schedule(p)),[])
    def test_empty(self):
        f=fixture(); f['tasks']=[]; self.assertEqual(solve(parse(f))['makespan'],0)
if __name__=='__main__': unittest.main()
