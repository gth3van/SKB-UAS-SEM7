import unittest
import numpy as np
from src.plant import PathModel, analytic_step, gains, load, simulate
from scripts.verify import SCENARIOS, bounds, open_loop, steady


class TestPlant(unittest.TestCase):
    def test_transcription_and_order(self):
        # Independent fixtures from Eq. 20, 21 and 22, row-major.
        values = (
            [(5,300,60),(12,150,50),(3,40,60),(-15,40,50)],
            [(12,600,60),(25,600,60),(9,60,60),(-50,60,60)],
            [(1,70,15),(-15,70,15),(0,None,None),(-1,30,15)])
        for name, expected in zip(SCENARIOS, values):
            self.assertEqual([p for row in load(name) for p in row],
                             [PathModel(*triple) for triple in expected])

    def test_each_step_delay_tau_gain(self):
        records = open_loop()
        self.assertEqual(len(records), 24)
        for r in records:
            self.assertTrue(r["passed"], r)

    def test_baseline(self):
        y = simulate(load("nominal"), np.zeros((150, 2)), 1., (80, 140))
        np.testing.assert_array_equal(y, np.tile([80, 140], (150, 1)))

    def test_coupled_pulses(self):
        # Delayed pulse = shifted pair of opposite steps. Check both columns together.
        t = np.arange(851)
        u = np.zeros((len(t),2))
        model = load("nominal")
        exact = np.zeros_like(u)
        for j, (start, end, amplitude) in enumerate([(3, 80, 1.2), (20, 93, 3.1)]):
            u[start:end,j] = amplitude
            for i in range(2):
                p = model[i][j]
                exact[:,i] += amplitude*(analytic_step(p,t-start) - analytic_step(p,t-end))
        np.testing.assert_allclose(simulate(model, u, 1.), exact, atol=1e-11, rtol=0)

    def test_zero_path(self):
        y = simulate(load("case2"), np.tile([6.,0.],(300,1)),1.)
        np.testing.assert_array_equal(y[:,1], 0.)

    def test_invalid_grid_or_input(self):
        for dt in (0., -1., 3., float("nan")):
            with self.assertRaises(ValueError):
                simulate(load("nominal"), [[1.,0.]], dt)
        with self.assertRaises(ValueError):
            simulate(load("case1"), [[1.,float("nan")]], 1.)

    def test_static_solution(self):
        rows = steady()
        self.assertEqual([r["feasible"] for r in rows], [True, True, False])
        self.assertAlmostEqual(rows[0]["rga_11"], 75/111)
        self.assertTrue(all(r["residual_inf"] < 1e-10 for r in rows))
        np.testing.assert_allclose(gains(load("case2")) @ [320.,20.], [20.,-20.])
        self.assertEqual((rows[2]["co_max"],rows[2]["map_min"]), (86.,130.))

    def test_actuator_bounds_strengthen_delay_bound(self):
        for row in bounds():
            self.assertGreater(row["IAE_div_abs_delta_s"], 50.)
            self.assertGreater(row["ISE_div_delta2_s"], 50.)
            self.assertGreater(row["ITAE_div_abs_delta_s2"], 1250.)
