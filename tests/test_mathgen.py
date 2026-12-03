"""Vérifie que chaque exercice généré a la bonne réponse, calculée indépendamment."""
import calendar
import datetime as dt
import math
import random
import unittest

from entrainement_maths import mathgen as mg


def _eval(expr):
    env = {"__builtins__": {}, "math": math, "sorted": sorted, "sum": sum}
    return eval(expr, env)


class TestProblems(unittest.TestCase):
    def test_all_modules_all_levels(self):
        for name, mod in mg.MODULES.items():
            for level in range(1, mod.levels + 1):
                rng = random.Random(f"{name}-{level}")
                for _ in range(300):
                    p = mod.gen(rng, level)
                    tag = (name, level, p.question)
                    self.assertTrue(p.question.strip(), tag)
                    self.assertEqual(p.module, name)
                    self.assertEqual(p.level, level)
                    if p.expr and name != "doomsday":
                        v = _eval(p.expr)
                        if p.kind == "bool":
                            self.assertEqual(bool(v), p.answer, tag)
                        else:
                            self.assertTrue(
                                math.isclose(float(v), float(p.answer), rel_tol=1e-9, abs_tol=1e-9),
                                tag + (v, p.answer))
                    if p.kind == "num":
                        self.assertIsInstance(p.answer, (int, float), tag)
                        self.assertTrue(mg.check(p, str(p.answer)), tag)
                        if p.tol_rel == 0 and p.tol_abs == 0:
                            self.assertFalse(mg.check(p, str(p.answer * 1.37 + 7.3)), tag)
                    elif p.kind == "bool":
                        self.assertTrue(mg.check(p, "o" if p.answer else "n"), tag)
                        self.assertFalse(mg.check(p, "n" if p.answer else "o"), tag)

    def test_bool_modules_are_balanced(self):
        for name, level in (("div_crit", 3), ("mod9_check", 3)):
            rng = random.Random(7)
            trues = sum(mg.MODULES[name].gen(rng, level).answer for _ in range(400))
            self.assertTrue(120 < trues < 280, (name, trues))

    def test_make_problem_clamps_level(self):
        rng = random.Random(1)
        self.assertEqual(mg.make_problem("mul_2x1", 99, rng).level, 3)
        self.assertEqual(mg.make_problem("add", -4, rng).level, 1)


class TestParsing(unittest.TestCase):
    def test_parse_number(self):
        cases = {"12,5": 12.5, "12.5 %": 12.5, "6e7": 6e7, "6x10^7": 6e7, "6*10^7": 6e7, "6 × 10^7": 6e7,
                 "10^-3": 0.001, "−3": -3.0, "1 234": 1234.0, "0,375": 0.375}
        for text, expected in cases.items():
            self.assertAlmostEqual(mg.parse_number(text), expected, msg=text)
        self.assertAlmostEqual(mg.parse_number("5/12"), 5 / 12)
        self.assertIsNone(mg.parse_number("abc"))
        self.assertIsNone(mg.parse_number(""))
        self.assertIsNone(mg.parse_number("1/0"))

    def test_parse_bool(self):
        for t in ("o", "Oui", "y", "VRAI", "1"):
            self.assertTrue(mg.parse_bool(t))
        for t in ("n", "Non", "faux", "0"):
            self.assertFalse(mg.parse_bool(t))
        self.assertIsNone(mg.parse_bool("peut-être"))

    def test_tolerance(self):
        p = mg.Problem("round_est", 1, "q", 2496, tol_rel=0.05)
        self.assertTrue(mg.check(p, "2500"))
        self.assertTrue(mg.check(p, "2 400"))
        self.assertFalse(mg.check(p, "2000"))
        q = mg.Problem("log_est", 2, "q", 3.778, tol_abs=0.01)
        self.assertTrue(mg.check(q, "3,78"))
        self.assertFalse(mg.check(q, "3,8"))

    def test_fmt(self):
        self.assertEqual(mg.fmt(12345), "12 345")
        self.assertEqual(mg.fmt(12.5), "12,5")
        self.assertEqual(mg.fmt(3.0), "3")
        self.assertEqual(mg.sci(6307200), "6,31 × 10^6")


class TestDoomsday(unittest.TestCase):
    def test_against_datetime(self):
        rng = random.Random(1)
        for _ in range(20000):
            y = rng.randint(1600, 2399)
            m = rng.randint(1, 12)
            d = rng.randint(1, calendar.monthrange(y, m)[1])
            self.assertEqual(mg.weekday_doomsday(y, m, d), dt.date(y, m, d).isoweekday() % 7, (y, m, d))

    def test_worked_example_bastille(self):
        self.assertEqual(mg.WEEKDAYS0[mg.weekday_doomsday(1789, 7, 14)], "mardi")
        self.assertEqual(mg.doomsday_of_year(1789), 6)  # samedi

    def test_weekday_answers_accepted(self):
        p = mg.Problem("doomsday", 1, "q", "mardi", kind="text")
        for t in ("mardi", "Mar", "2", "MARDI"):
            self.assertTrue(mg.check(p, t), t)
        self.assertFalse(mg.check(p, "lundi"))
        s = mg.Problem("doomsday", 1, "q", "dimanche", kind="text")
        self.assertTrue(mg.check(s, "7"))
        self.assertTrue(mg.check(s, "dim"))


class TestForms(unittest.TestCase):
    def test_parallel_forms(self):
        sig = None
        texts = []
        for form in ("T0", "T1", "T2", "T3"):
            f = mg.make_test_form(form)
            self.assertEqual(len(f), 20)
            s = sorted((p.module, p.level) for p in f)
            sig = sig or s
            self.assertEqual(s, sig)
            texts.append([p.question for p in f])
            self.assertEqual([p.question for p in mg.make_test_form(form)], texts[-1])  # déterministe
        self.assertEqual(len({tuple(t) for t in texts}), 4)  # formes différentes


if __name__ == "__main__":
    unittest.main()
