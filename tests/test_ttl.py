"""📜 TTL: 💴 HUB_FLOWS・▶️ 実験の引数・回路（spec）が同じ値・同じ型で行き来し、🧠 概念の関係が両向きの弁になる。"""
import json
import random
import unittest

from fixedq import ONE

from fluidfullspeedsimulation import EXPERIMENTS, HUB_FLOWS, experiment_defaults, export_ttl, hub_network, hub_spec, main, run_experiment
from moniac_engine import FIELD, Iri, Literal, field_value, build, model_ttl, read_ttl, simulate, spec_ttl, ttl_model, ttl_spec, write_ttl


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

    def test_constants_roundtrip_and_override_only_while_running(self):
        """🔢 実験が使う定数（竹・麺・カム表…）も TTL で。差し替えは回している間だけ、終われば元どおり。"""
        import json
        from fluidfullspeedsimulation import BAMBOO, constant_models, constants_overridden, tunable_constants
        import fluidfullspeedsimulation as ffss
        models = constant_models()
        self.assertTrue({"BAMBOO", "STRAND", "RIG_OPEN", "CAM_TABLE", "NOODLES"} <= set(models))
        self.assertNotIn("HUB_FLOWS", models)                                  # 💴 は hubs で
        self.assertNotIn("ONE", models)                                        # 🔒 取り込んだ定数（fixedq）は触らない
        self.assertEqual(json.dumps(ttl_model("constant", export_ttl("constants")), sort_keys=True),
                         json.dumps(models, sort_keys=True))
        before = run_experiment("E10")
        for size in tries(4, digits=(2, 2)):
            with self.subTest(size=size):
                text = f"@prefix f: <{FIELD}> .\n<urn:ffss:constant:BAMBOO> f:size {size!r} .\n"
                after = run_experiment("E10", constants=ttl_model("constant", text))
                self.assertEqual(after["constants"], ["BAMBOO"])
                self.assertNotEqual(after["checks"], before["checks"])
                self.assertEqual(ffss.BAMBOO, BAMBOO)                          # 終われば元どおり
        with constants_overridden({"CAM_TABLE": {"value": ((0, 0), (0.02, 0.0002))}}):
            self.assertEqual(ffss.CAM_TABLE, [[0.0, 0.0], [0.02, 0.0002]])     # 元の形（リスト・浮動小数）に
        self.assertEqual(ffss.CAM_TABLE, tunable_constants()["CAM_TABLE"])
        for bad in ({"NOPE": {"value": 1}}, {"BAMBOO": {"sizes": 1}}, {"SKY": {"size": 1}}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                run_experiment("E10", constants=bad)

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
            path.write_text(f"<urn:ffss:constant:NOPE> <{FIELD}value> 1 .\n", encoding="utf-8")
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                main(["run", "E01", "--ttl", str(path)])
            path.write_text(f"<urn:ffss:constant:BAMBOO> <{FIELD}size> 0.05 .\n", encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(main(["run", "E10", "--ttl", str(path), "--json"]), 0)
            self.assertEqual(json.loads(out.getvalue())["constants"], ["BAMBOO"])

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
        self.assertEqual(ttl_spec(text), {})
        declared = text + f'<urn:ffss:link> <{FIELD}tau> 4 .\n<urn:x:q> <{FIELD}direction> "forward" .\n'
        spec = ttl_spec(declared + "<urn:x:a> <urn:x:q> <urn:x:b> .")
        self.assertEqual(spec["links"], [dict(src="urn:x:a", dst="urn:x:b", tau=4, law="valve")])
        self.assertEqual(ttl_spec(text + f"<urn:ffss:link> <{FIELD}tau> 4 ."), {})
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
        self.assertEqual([field_value(v) for v in values], [7, 0.5, 1e-3, -2, 0.5, 'two\nlines "quoted"', "it's", "é\t", True, (1, (2,))])
        self.assertEqual([type(field_value(v)) for v in values[:5]], [int, float, float, int, float])
        self.assertIsInstance(values[0], Literal)
        self.assertEqual(read_ttl(write_ttl(triples)), triples)


if __name__ == "__main__":
    unittest.main()
