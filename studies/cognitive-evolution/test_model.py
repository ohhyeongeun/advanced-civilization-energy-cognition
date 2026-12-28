import math
import unittest
from model import fitness, optimum, overlap, probability_superior, rows


class ModelTests(unittest.TestCase):
    def test_zero(self):
        self.assertEqual(optimum(1, 1, 0.5, 10), 0)
        self.assertEqual(optimum(8, 1, 0.5, 0), 0)

    def test_linear_cost(self):
        self.assertEqual(optimum(4, 1, 0, 10), 3)
        self.assertEqual(optimum(4, 1, 0, 1), 1)

    def test_grid_and_first_order(self):
        for A in (2, 4, 8):
            for c in (0.5, 1, 2):
                for d in (0, 0.5, 1):
                    for B in (1, 10):
                        x = optimum(A, c, d, B)
                        self.assertTrue(0 <= x <= B)
                        self.assertGreaterEqual(fitness(x,A,c,d)+1e-12, max(fitness(B*i/1000,A,c,d) for i in range(1001)))
                        if 0 < x < B:
                            self.assertAlmostEqual(A/(1+x)-c-d*x, 0, places=10)

    def test_monotonicity(self):
        self.assertGreaterEqual(optimum(8,1,.5,10), optimum(4,1,.5,10))
        self.assertGreaterEqual(optimum(4,.5,.5,10), optimum(4,1,.5,10))
        self.assertGreaterEqual(optimum(4,1,.5,10), optimum(4,1,1,10))
        self.assertGreaterEqual(optimum(4,1,.5,10), optimum(4,1,.5,1))

    def test_overlap(self):
        self.assertEqual(overlap(0,0,1), 1)
        self.assertAlmostEqual(overlap(2,0,1), .31731050786291415)
        self.assertEqual(overlap(2,0,1), overlap(0,2,1))
        self.assertGreater(overlap(1,0,1), overlap(2,0,1))
        self.assertAlmostEqual(probability_superior(2,0,1), .9213503964748575)
        self.assertAlmostEqual(probability_superior(2,0,1)+probability_superior(0,2,1),1)

    def test_invalid(self):
        for args in ((1,0,0,1),(1,1,-1,1),(1,1,0,-1),(math.nan,1,0,1)):
            with self.assertRaises(ValueError):
                optimum(*args)
        with self.assertRaises(ValueError):
            overlap(0,0,0)

    def test_rows(self):
        self.assertEqual(len(list(rows())), 60)


if __name__ == '__main__':
    unittest.main()
