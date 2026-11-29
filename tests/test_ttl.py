"""📜 TTL: 💴 HUB_FLOWS・▶️ 実験の引数・回路（spec）が同じ値・同じ型で行き来し、🧠 概念の関係が両向きの弁になる。"""
import random
import unittest

from fixedq import ONE

from fluidfullspeedsimulation import EXPERIMENTS, HUB_FLOWS, experiment_defaults, export_ttl, hub_network, hub_spec, main, run_experiment
from moniac_engine import FIELD, Iri, build, model_ttl, read_ttl, simulate, spec_ttl, ttl_model, ttl_spec, write_ttl


def tries(seed, n=4, digits=(1, 3)):
    """試す値は A×10^-N（A・N は乱数）。"""
    rng = random.Random(seed)
    return [round(rng.uniform(1, 9.9), 2) * 10 ** -rng.randint(*digits) for _ in range(n)]


class TTLTest(unittest.TestCase):
    def test_hub_roundtrip(self):
        text = model_ttl("hub", HUB_FLOWS)
        restored = ttl_model("hub", text)
        self.assertEqual(restored, HUB_FLOWS)
        self.assertEqual(model_ttl("hub", restored), text)
        for name, fields in HUB_FLOWS.items():
            for key, value in fields.items():
                self.assertIs(type(restored[name][key]), type(value))

    def test_hub_parameters_rebuild_the_same_network(self):
        for name, fields in ttl_model("hub", export_ttl("hubs")).items():
            with self.subTest(name=name):
                original, rebuilt = hub_network(name).run(64), hub_network(name, **fields).run(64)
                self.assertEqual(original["volumes_q"], rebuilt["volumes_q"])
                self.assertEqual(original["links"], rebuilt["links"])
                self.assertEqual(rebuilt["conservation_error_q"], 0)

    def test_hub_circuit_from_ttl(self):
        for name in HUB_FLOWS:
            with self.subTest(name=name):
                spec = hub_spec(name)
                self.assertEqual(ttl_spec(spec_ttl(spec)), spec)
                self.assertEqual(ttl_spec(export_ttl(name)), spec)
                self.assertEqual(build(ttl_spec(export_ttl(name))).run(64)["volumes_q"], hub_network(name).run(64)["volumes_q"])

    def test_experiment_defaults_roundtrip_and_override(self):
        defaults = experiment_defaults()
        self.assertEqual(set(defaults), set(EXPERIMENTS))
        self.assertEqual(ttl_model("experiment", export_ttl("experiments")), defaults)
        self.assertEqual(run_experiment("E01", **ttl_model("experiment", export_ttl("experiments"))["E01"])["checks"],
                         run_experiment("E01")["checks"])
        for rate in tries(1, digits=(4, 5)):
            with self.subTest(rate=rate):
                text = f"@prefix f: <{FIELD}> .\n<urn:ffss:experiment:E01> f:rate {rate!r} .\n"
                out = run_experiment("E01", **ttl_model("experiment", text)["E01"])
                self.assertTrue(out["ok"])
                self.assertNotEqual(out["checks"], run_experiment("E01")["checks"])

    def test_cli_ttl_and_run_override(self):
        import contextlib, io, tempfile, pathlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(main(["ttl", "experiments"]), 0)
        self.assertEqual(ttl_model("experiment", buf.getvalue()), experiment_defaults())
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "e01.ttl"
            path.write_text(f"<urn:ffss:experiment:E01> <{FIELD}rate> 2.5e-4 .\n", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["run", "E01", "--ttl", str(path)]), 0)
            path.write_text(f"<urn:ffss:experiment:E99> <{FIELD}rate> 1 .\n", encoding="utf-8")
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                main(["run", "E01", "--ttl", str(path)])

    def test_concepts_diffuse_through_two_way_valves(self):
        for tau in tries(2, digits=(-1, 1)):
            with self.subTest(tau=tau):
                text = ("@prefix ex: <urn:example:> .\n@prefix f: <urn:ffss:field:> .\n"
                        f"ex:relatedTo f:tau {tau!r} .\nex:A ex:relatedTo ex:B , ex:C ; ex:label \"A\"@ja .\n"
                        "ex:B ex:relatedTo ex:A .\nex:A f:volume 3 .\n<urn:ffss:spec> f:dt 0.5 ; f:t_end 400 .\n")
                spec = ttl_spec(text)
                self.assertEqual([t["name"] for t in spec["tanks"]], ["urn:example:A", "urn:example:B", "urn:example:C"])
                self.assertEqual(len(spec["links"]), 4)                     # 🧠 A–B（2 回書いても 1 本）と A–C、どれも両向き
                self.assertTrue(all(ln["law"] == "valve" and ln["tau"] == tau for ln in spec["links"]))
                res = simulate(text)
                self.assertEqual(res["conservation_error_q"], 0)
                self.assertEqual(sum(res["volumes_q"].values()), 3 * ONE)               # ⚖️ 1 ulp も減らない
                self.assertTrue(all(abs(v / ONE - 1.0) < 1e-3 for v in res["volumes_q"].values()))   # 3 つに均される

    def test_carry_keeps_every_drop_while_retuning(self):
        """📦 係数を変えて組み直しても、槽と遅れの管の中身を引き継ぐ（💴 は遅れの管あり）。同じ係数なら続きもビット単位で同じ。"""
        for name in HUB_FLOWS:
            with self.subTest(name=name):
                spec = ttl_spec(export_ttl(name))
                first, twin = build(spec), build(spec)
                for n in range(40):
                    first.step(n), twin.step(n)
                same = build(spec).carry(first)
                for tau in tries(3, digits=(-2, -1)):
                    tuned = build({**spec, "links": [{**ln, "tau": tau} if "tau" in ln else ln for ln in spec["links"]]})
                    self.assertEqual(tuned.carry(first).total_q(), first.total_q())
                for n in range(40, 80):
                    twin.step(n), same.step(n)
                self.assertEqual([nd["v"] for nd in same.nodes.values()], [nd["v"] for nd in twin.nodes.values()])
                bumped = build(spec).carry(first, add={spec["tanks"][1]["name"]: 1})
                self.assertEqual(bumped.total_q(), first.total_q() + ONE)
        with self.assertRaises(ValueError):
            build(hub_spec("money")).carry(build(hub_spec("gold")))

    def test_relation_defaults_and_errors(self):
        text = "<urn:x:a> <urn:x:p> <urn:x:b> .\n"
        with self.assertRaisesRegex(ValueError, "f:tau"):
            ttl_spec(text)
        spec = ttl_spec(text + f"<urn:ffss:link> <{FIELD}tau> 4 .\n<urn:x:q> <{FIELD}tau> 9 .\n<urn:x:a> <urn:x:q> <urn:x:b> .\n")
        self.assertEqual([ln["tau"] for ln in spec["links"]], [4, 4, 9, 9])          # 述語の係数が既定より先
        self.assertEqual([t["name"] for t in spec["tanks"]], ["urn:x:a", "urn:x:b"])   # 述語（urn:x:q）は槽にならない
        alone = ttl_spec(text + f"<urn:ffss:link> <{FIELD}tau> 4 .\n<urn:x:c> <urn:x:label> \"c\"@en .\n")
        self.assertEqual([t["name"] for t in alone["tanks"]], ["urn:x:a", "urn:x:b", "urn:x:c"])   # 値だけの概念も空の槽
        for bad in (f"<urn:ffss:link:1> <{FIELD}law> \"pump\" .", f"<urn:ffss:spec> <{FIELD}dt> 1 .\n<urn:ffss:spec> <{FIELD}dt> 2 .",
                    "[] <urn:x:p> <urn:x:b> .", "ex:a <urn:x:p> <urn:x:b> .", "<urn:x:a> <urn:x:p> <urn:x:b>"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                ttl_spec(bad)

    def test_turtle_subset(self):
        text = ('@base <urn:b:> .\nPREFIX ex: <urn:example:>\n@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n'
                '# comment\n<s> a ex:C ;\n ex:n "7"^^xsd:integer , "0.5"^^xsd:decimal , 1e-3 , -2 , .5 ;\n'
                ' ex:t """two\nlines "quoted\\"""" , \'it\\\'s\' , "\\u00e9\\t" , true ;\n ex:j "[1, [2]]"^^<urn:ffss:parameter-json> ; .\n')
        triples = read_ttl(text)
        self.assertEqual(triples[0], ("urn:b:s", "http://www.w3.org/1999/02/22-rdf-syntax-ns#type", "urn:example:C"))
        self.assertIsInstance(triples[0][2], Iri)
        values = [o for _s, _p, o in triples[1:]]
        self.assertEqual(values, [7, 0.5, 1e-3, -2, 0.5, 'two\nlines "quoted"', "it's", "é\t", True, (1, (2,))])
        self.assertEqual([type(v) for v in values[:5]], [int, float, float, int, float])
        self.assertEqual(read_ttl(write_ttl(triples)), triples)


if __name__ == "__main__":
    unittest.main()
