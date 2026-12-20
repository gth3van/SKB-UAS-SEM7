import unittest
import numpy as np
from src.control import Gains
from src.closed_loop import NOMINAL, Design, run, Bank, patient, delay_profile
from src.plant import CFG, simulate


class TestClosed(unittest.TestCase):
    g = (Gains(.08,.0003,.3,.9,.7),Gains(.03,.0005,.1,.95,.8))
    controller = Design(g,True,True)

    def test_physical_plant_replay(self):
        for name in ("nominal","case1","case2"):
            model = patient(name)
            result = run(self.controller,model,horizon=300)
            np.testing.assert_allclose(result["y"],simulate(model,result["u"],1.,CFG["y0"]),atol=1e-11,rtol=0)
            self.assertTrue(np.all(result["u"][0]>0))
            self.assertTrue(np.all((result["u"]>=0)&(result["u"]<=CFG["input_max"])))

    def test_perfect_and_mismatch(self):
        a = run(self.controller,tf=0)
        b = run(self.controller,tf=13)
        np.testing.assert_array_equal(b["residual"],0.)
        np.testing.assert_array_equal(a["u"],b["u"])
        m = patient(shift=-10)
        a,b = run(self.controller,m,tf=0), run(self.controller,m,tf=13)
        self.assertGreater(abs(a["u"]-b["u"]).max(),.001)
        np.testing.assert_array_equal(a["residual"][:41],0.)

    def test_no_delay_feedback_and_filter(self):
        r = run(self.controller,noise_sd=1,seed=7)
        fast = Bank(NOMINAL,1.,fast=True)
        z = np.zeros(2)
        a = np.exp(-1/13)
        for k,v in enumerate(r["residual"]):
            np.testing.assert_allclose(r["feedback"][k],fast.read(r["u"],k)+z,atol=1e-12)
            z = a*z + (1-a)*v

    def test_variable_delay_fixed_limit(self):
        u = np.random.default_rng(26).random((300,2))
        bank = Bank(NOMINAL,1.)
        table = np.tile([60.,50.],(300,1))
        y = [bank.read(u,k,table) for k in range(300)]
        np.testing.assert_allclose(y,simulate(NOMINAL,u,1.),atol=1e-11,rtol=0)
        T = delay_profile(np.arange(1001))
        self.assertTrue((T>=15).all() and (T<=60).all() and abs(np.diff(T,axis=0)).max()<1)

    def test_fractional_delay_constant_step(self):
        u = np.ones((100,2))
        bank = Bank(NOMINAL,1.)
        table = np.tile([60.3,50.7],(100,1))
        y = np.array([bank.read(u,k,table) for k in range(100)])
        for i in (0,1):
            expected = sum(p.gain*(1-np.exp(-np.maximum(np.arange(100)-table[0,j],0)/p.tau_s))
                           for j,p in enumerate(NOMINAL[i]))
            np.testing.assert_allclose(y[:,i],expected,atol=1e-11,rtol=0)

    def test_noise_pairs(self):
        a = run(self.controller,noise_sd=2.,seed=727)
        b = run(Design(self.g),noise_sd=2.,seed=727)
        np.testing.assert_allclose(a["measurement"]-a["y"],b["measurement"]-b["y"],atol=1e-12)
