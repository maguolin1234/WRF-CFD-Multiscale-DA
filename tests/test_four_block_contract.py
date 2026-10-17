import ast,csv,re,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def read_cfg(p):
    tree=ast.parse(p.read_text(encoding='utf-8'),filename=str(p))
    for node in tree.body:
        if isinstance(node,(ast.Assign,ast.AnnAssign)):
            targets=node.targets if isinstance(node,ast.Assign) else [node.target]
            if not any(isinstance(t,ast.Name) and t.id=='CASE_CFG' for t in targets):continue
            obj=node.value
            if not isinstance(obj,ast.Dict):continue
            out={}
            for k,v in zip(obj.keys,obj.values):
                name=ast.literal_eval(k)
                if isinstance(v,ast.Call):
                    attrs={z.arg:z.value for z in v.keywords}
                elif isinstance(v,ast.Dict):
                    attrs={ast.literal_eval(a):b for a,b in zip(v.keys,v.values)}
                else:continue
                key='requested_times' if 'requested_times' in attrs else 'requested'
                if key in attrs:out[name]=tuple(float(x) for x in ast.literal_eval(attrs[key]))
            return out
    raise AssertionError('No CASE_CFG found in '+str(p))

class TestFortyMinuteSnapshotPolicy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d=ROOT/'analysis/vtk'
        cls.extract=read_cfg(d/'01_extract_four_times.py')
        cls.plot=read_cfg(d/'02_plot_four_times.py')
        cls.stw=read_cfg(ROOT/'analysis/section_3_3/paper2_3_3_streamwise_extract_v6_5CASES.py')
    def test_eight_complete_cases(self):
        self.assertEqual(8,len(self.extract))
        self.assertEqual(self.extract,self.plot)
    def test_four_distinct_ordered_blocks(self):
        for k,ids in self.extract.items():
            with self.subTest(k=k):
                self.assertEqual(4,len(ids))
                self.assertEqual(4,len(set(ids)))
                self.assertEqual(list(ids),sorted(ids))
                self.assertTrue(all(580<=b-a<=620 for a,b in zip(ids,ids[1:])))
    def test_streamwise_five_overlap(self):
        expected={
        'S2_04_NUDGE_CFD':'S2_04_NoDA',
        'S1_15_NUDGE_CFD':'S1_15_NoDA',
        'S1_15_NUDGE_CFD_DA3':'S1_15_DA',
        'S2_20_NUDGE_CFD':'S2_20_NoDA',
        'S2_20_NUDGE_CFD_DA3':'S2_20_DA',
        }
        self.assertEqual(set(expected),set(self.stw))
        for k,v in expected.items(): self.assertEqual(self.stw[k],self.extract[v],k)
    def test_local_compare_case_map(self):
        p=ROOT/'analysis/vtk/03_compare_clouds_local_four_times.py'
        tree=ast.parse(p.read_text(encoding='utf-8'))
        for node in tree.body:
            if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='CASE_TIMESETS' for t in node.targets):
                val=ast.literal_eval(node.value);break
        else: self.fail('No CASE_TIMESETS in local compare')
        self.assertEqual(self.extract,{k:tuple(map(float,v)) for k,v in val.items()})
    def test_config_csv_same(self):
        rows=list(csv.DictReader((ROOT/'config/forty_min_case_registry.csv').read_text(encoding='utf-8').splitlines()))
        self.assertEqual(set(self.extract),{r['case_key'] for r in rows})
        for r in rows:
            self.assertEqual(4,int(r['n_blocks']))
            self.assertEqual(self.extract[r['case_key']],tuple(float(x) for x in r['solver_output_times_seconds'].split(';')))
    def test_no_six_set_mean_in_local_comparison(self):
        f=(ROOT/'analysis/vtk/03_compare_clouds_local_four_times.py').read_text(encoding='utf-8')
        self.assertIn('build_modk_four_mean',f)
        self.assertIn('mean6sets export MUST NOT be used',f)
        self.assertIn('grid mismatch',f)
    def test_solver_new5_and_no_real_obs_input(self):
        case=(ROOT/'openfoam/case_template/system/controlDict').read_text(encoding='utf-8')
        self.assertIn('application     terrainSolver_mod2_new5;',case)
        self.assertNotIn('application     terrainSolver_mod2_new4;',case)
        self.assertFalse((ROOT/'openfoam/case_template/constant/ABLProperties').exists())
        self.assertFalse(any(ROOT.rglob('*_bc.dat')))

if __name__=='__main__': unittest.main()
