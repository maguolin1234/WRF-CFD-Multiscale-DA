import importlib.util,os,unittest
from pathlib import Path
from unittest.mock import patch
MODULE=Path(__file__).resolve().parents[1]/'coupling/MMC_processing/data_rewrite_new_newtest_org_modbc.py'
class TestMod1Synthetic(unittest.TestCase):
    def load(self,values):
        with patch.dict(os.environ,values,clear=False):
            spec=importlib.util.spec_from_file_location('paper2_mod1',MODULE)
            mod=importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod
    def test_synthetic_ws_direction_and_w_scaling(self):
        m=self.load({'PAPER2_OBS_WS_100M':'7.0','PAPER2_MODEL_WS_100M':'10.0',
                     'PAPER2_OBS_WD_100M_DEG':'150.0','PAPER2_MODEL_WD_100M_DEG':'165.0',
                     'PAPER2_DIRECT_WS_FACTOR':'','PAPER2_DIRECT_DELTA_WD_DEG':''})
        ws,wd,w=m._get_correction_factors()
        self.assertAlmostEqual(ws,.7);self.assertAlmostEqual(wd,-15);self.assertAlmostEqual(w,.7)
        u,v,z=m._correct_mean_velocity(0,-10,2,ws,wd,w)
        self.assertAlmostEqual(u,-7*__import__('math').sin(__import__('math').radians(345)),places=10)
        self.assertAlmostEqual(v,-7*__import__('math').cos(__import__('math').radians(345)),places=10)
        self.assertAlmostEqual(z,1.4)
    def test_requires_inputs(self):
        m=self.load({'PAPER2_OBS_WS_100M':'','PAPER2_MODEL_WS_100M':'',
                     'PAPER2_OBS_WD_100M_DEG':'','PAPER2_MODEL_WD_100M_DEG':'',
                     'PAPER2_DIRECT_WS_FACTOR':'','PAPER2_DIRECT_DELTA_WD_DEG':''})
        with self.assertRaises(ValueError): m._get_correction_factors()
if __name__=='__main__': unittest.main()
