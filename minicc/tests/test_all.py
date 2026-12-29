import unittest
from itertools import product
from minicc.lexer import lex
from minicc.parser import parse
from minicc.ast_nodes import Assign, Bin
from minicc.codegen import generate
from minicc.vm import run, equivalent
from minicc.cfg import build
from minicc.analysis import reaching, liveness
from minicc.passes import constfold, constprop, copyprop, dce, algebraic, cse
from minicc.passmanager import run as optimize
from minicc.tac import Instr


class Tests(unittest.TestCase):
    def code(self, s):
        return generate(parse(s))

    def test_lexer(self):
        self.assertEqual(
            [x.text for x in lex("a=2;//x\nprint(a);")][0:4], ["a", "=", "2", ";"]
        )

    def test_precedence(self):
        x = parse("a=1+2*3;").body[0].expr
        self.assertIsInstance(x, Bin)
        self.assertEqual(x.op, "+")
        self.assertEqual(x.right.op, "*")

    def test_tac_vm(self):
        self.assertEqual(run(self.code("a=2; print(a*3);"))[0], [6])

    def test_cfg_if(self):
        self.assertGreaterEqual(
            len(build(self.code("if (1) { print(1); } else { print(2); }"))), 3
        )

    def test_cfg_while(self):
        self.assertGreaterEqual(len(build(self.code("a=0; while(a<2){a=a+1;}"))), 3)

    def test_step_limit(self):
        with self.assertRaises(RuntimeError):
            run(self.code("while(1){}"), 20)

    def test_reaching(self):
        r = reaching(self.code("a=1; b=a;"))
        self.assertTrue(r["out"])

    def test_liveness(self):
        x = liveness(self.code("a=1; b=a; print(b);"))
        self.assertEqual(x["use"][0], set())
        self.assertEqual(x["out"][0], set())

    def test_constfold(self):
        self.assertIn("= 5", str(constfold.run(self.code("a=2+3;"))[0][0]))

    def test_constprop(self):
        self.assertEqual(run(constprop.run(self.code("a=4;b=a;print(b);"))[0])[0], [4])

    def test_copyprop(self):
        self.assertEqual(run(copyprop.run(self.code("a=4;b=a;print(b);"))[0])[0], [4])

    def test_equivalence(self):
        c = self.code("a=4;b=a+2;print(b);")
        o, _ = optimize(c, ["copyprop", "constprop", "constfold"], True)
        self.assertTrue(equivalent(c, o))

    def test_orders_different_code(self):
        c = self.code("a=4;b=a+2;print(b);")
        a, _ = optimize(c, ["constfold", "constprop"])
        b, _ = optimize(c, ["constprop", "constfold"])
        self.assertNotEqual(str(a), str(b))

    def test_dce(self):
        c = self.code("a=1; b=2; print(a);")
        o, changed = dce.run(c)
        self.assertTrue(changed)
        self.assertEqual(run(o)[0], [1])
        self.assertNotIn("b = 2", "\n".join(map(str, o)))

    def test_dce_keeps_division(self):
        c = self.code("a=1/0; print(2);")
        o, _ = dce.run(c)
        with self.assertRaises(RuntimeError):
            run(o)

    def test_dce_orders_different_code(self):
        c = self.code("a=4;b=a+2;print(b);")
        a, _ = optimize(c, ["constprop", "constfold", "dce"])
        b, _ = optimize(c, ["dce", "constfold", "constprop"])
        self.assertNotEqual(str(a), str(b))

    def test_global_if(self):
        c = self.code("a=4; if (1) { b=a; } else { b=a; } print(b);")
        o, _ = constprop.run(c)
        self.assertTrue(equivalent(c, o))

    def test_global_while(self):
        c = self.code("a=4; n=2; while(n>0){a=a+1;n=n-1;} print(a);")
        o, _ = constprop.run(c)
        self.assertTrue(equivalent(c, o))
        self.assertIn("a", str(o))

    def test_nested_loops(self):
        c = self.code("a=1;n=2;while(n>0){m=2;while(m>0){a=a+1;m=m-1;}n=n-1;}print(a);")
        for p in (constprop, copyprop, algebraic, cse, dce):
            self.assertTrue(equivalent(c, p.run(c)[0]))

    def test_new_passes(self):
        c = self.code("a=3;b=a*2;c=a*2;d=b+0;print(d);")
        for p in (algebraic, cse):
            self.assertTrue(equivalent(c, p.run(c)[0]))

    def test_pass_differential(self):
        c = self.code("a=5;b=a+0;c=b*2;print(c);")
        for p in (constfold, constprop, copyprop, algebraic, cse, dce):
            self.assertTrue(equivalent(c, p.run(c)[0]))

    def test_undefined_is_zero(self):
        c = self.code("print(a);")
        o, _ = constprop.run(c)
        self.assertEqual(run(c)[0], [0])
        self.assertTrue(equivalent(c, o))

    def test_cse_self_destination(self):
        c = [
            Instr("copy", "a", 5),
            Instr("copy", "b", 3),
            Instr("+", "a", "a", "b"),
            Instr("+", "c", "a", "b"),
            Instr("print", "c"),
            Instr("halt"),
        ]
        o, _ = cse.run(c)
        self.assertEqual(run(o)[0], [11])

    def test_cse_self_destination_sequences(self):
        c = [
            Instr("copy", "a", 5),
            Instr("copy", "b", 3),
            Instr("+", "a", "a", "b"),
            Instr("+", "c", "a", "b"),
            Instr("print", "c"),
            Instr("halt"),
        ]
        for size in range(1, 4):
            for seq in product(
                ("constfold", "constprop", "copyprop", "algebraic", "cse", "dce"),
                repeat=size,
            ):
                self.assertTrue(equivalent(c, optimize(c, list(seq))[0]))
