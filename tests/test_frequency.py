import unittest
import numpy as np
from src.frequency import transfer, response, winding, margins
from src.closed_loop import NOMINAL, Design
from src.plant import simulate
from src.control import Gains


class FrequencyTests(unittest.TestCase):
    def test_winding_counts_known_zeros(self):
        q = np.exp(1j*np.linspace(0,np.pi,4097))
        self.assertEqual(winding((q-.1)*(q+.2)*(q-2))[0],2)
        self.assertEqual(winding((q-2)**2)[0],0)

    def test_impulse_dft(self):
        n = 12288
        frequencies = np.array([3,20,100,2024])
        q = np.exp(-2j*np.pi*frequencies/n)
        p = transfer(NOMINAL,q,1.)
        for j in range(2):
            u = np.zeros((n,2))
            u[0,j] = 1.
            freq = np.fft.rfft(simulate(NOMINAL,u,1.),axis=0)
            np.testing.assert_allclose(freq[frequencies],p[:,:,j],atol=1e-10)

    def test_margins_reference(self):
        w = np.linspace(.001,np.pi,10001)
        pm,gm = margins(w,2/(1+1j*w))
        self.assertAlmostEqual(pm[0][0],np.sqrt(3.),places=6)
        self.assertAlmostEqual(pm[0][1],120.,places=5)
        self.assertFalse(gm)
        _,gm = margins(w,2*np.exp(-1j*w))
        self.assertAlmostEqual(gm[0][1],.5)

    def test_regularization_identity(self):
        q = np.exp(-1j*np.linspace(.001,3,150))
        d = Design((Gains(.2,.001,.1,.85,.6),Gains(.1,.003,.2,1.1,.8)),True,True)
        char,L = response(d,NOMINAL,q)
        np.testing.assert_allclose(char,np.linalg.det(np.eye(2)+L)*(1-q)**1.95,atol=1e-12)
