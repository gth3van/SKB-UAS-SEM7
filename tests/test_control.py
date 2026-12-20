import unittest
import csv
import numpy as np
from math import gamma
from src.plant import ROOT
from src.control import weights, Channel, Gains, ratios, LEVELS, LABELS


class TestChannel(unittest.TestCase):
    def test_fig7_approximate_inputs(self):
        from src.control import triangles, FIG_E, FIG_DE, fig7_ratios
        for sets in (FIG_E,FIG_DE):
            for x in np.linspace(-60,60,1001):
                self.assertGreater(sum(triangles(x,sets)),0)
        np.testing.assert_allclose(fig7_ratios(-10,-5,.1),ratios(-1,-1))

    def test_gl_power_convergence(self):
        # At t=1, continuous RL operator on f=t^2 equals 2/Gamma(3-alpha).
        for alpha in (-.9,.6):
            errors = []
            for n in (100,200,400):
                value = weights(alpha,1/n,n+1) @ np.linspace(1.,0.,n+1)**2
                errors.append(abs(value-2/gamma(3-alpha)))
            self.assertLess(errors[2], .28*errors[0])
            self.assertLess(errors[2], .004)

    def test_integer_weights(self):
        np.testing.assert_array_equal(weights(-1,.5,4), [.5]*4)
        np.testing.assert_array_equal(weights(1,.5,4), [2,-2,0,0])

    def test_integer_equivalence(self):
        v = np.random.default_rng(67).normal(0,5,300)
        for aw in (True,False):
            for fuzzy in (True,False):
                def run(engine):
                    c = Channel(Gains(.7,.2,.8,1.,1.),0,.5,len(v),engine=engine,
                                antiwindup=aw,fuzzy=fuzzy)
                    return [c.step(1+x,x) for x in v]
                np.testing.assert_allclose(run("PID"),run("GL"),rtol=0,atol=2e-12)

    def test_clamp_and_release(self):
        for engine in ("PID","GL"):
            c = Channel(Gains(0,1,0,1,1),0,1,21,engine=engine)
            for _ in range(20):
                self.assertEqual(c.step(10,0)[0],6.)
            self.assertEqual(c.step(-1,0)[0],5.)

    def test_no_derivative_kick(self):
        c = Channel(Gains(0,0,1,.9,.7),0,1,2)
        self.assertEqual(c.step(20,0)[1],0.)

    def test_all_75_consequents(self):
        with (ROOT/"configs/paper_rules.csv").open(encoding="utf-8") as f:
            for row in csv.DictReader(f):
                i = LABELS.index(row["CE"])
                k = ["Kp","Ki","Kd"].index(row["gain"])
                for j,name in enumerate(LABELS):
                    expected = .1 + .15*LEVELS.index(row["E_"+name])
                    self.assertAlmostEqual(ratios((j-2)/2,(i-2)/2)[k],expected)
        np.testing.assert_allclose(ratios(0,0),[.25,.25,.1])
        np.testing.assert_allclose(ratios(.25,0),[.325,.25,.175])
        self.assertEqual(ratios(-10,10),ratios(-1,1))
