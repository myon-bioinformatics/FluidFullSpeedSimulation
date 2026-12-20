"""📜 TTL: 💴 HUB_FLOWS・▶️ 実験の引数・回路（spec）が同じ値・同じ型で行き来し、🧠 概念の関係が両向きの弁になる。"""
import json
import math
import random
import unittest

from fluidlib.fixedq import ONE

from ffss import EXPERIMENTS, HUB_FLOWS, experiment_defaults, export_ttl, hub_network, hub_spec, main, run_experiment
from fluidlib.moniac_engine import FIELD, Iri, Literal, field_value, build, model_ttl, read_ttl, simulate, spec_ttl, ttl_model, ttl_spec, write_ttl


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

    def test_labelled_circuit_keeps_ids_and_numeric_model(self):
        predicate = "http://www.w3.org/2000/01/rdf-schema#label"
        labels = {s.removeprefix("urn:ffss:tank:"): field_value(o)
                  for s, p, o in read_ttl(export_ttl("money")) if p == predicate}
        self.assertEqual(labels, {"central-bank": "中央銀行", "town": "市中",
                                  "bank-a": "メガバンクA", "bank-b": "メガバンクB", "bank-c": "メガバンクC",
                                  "sec-a": "証券A", "sec-b": "証券B", "sec-c": "証券C"})
        spec = hub_spec("money")
        self.assertEqual(ttl_spec(export_ttl("money")), spec)
        custom = spec_ttl(spec, node_labels={"central-bank": "任意の名前"})
        self.assertEqual(ttl_spec(custom), spec)
        self.assertIn(("urn:ffss:tank:central-bank", predicate, "任意の名前"), read_ttl(custom))
        for invalid in ({"missing": "名前"}, {"central-bank": " "}, {"central-bank": 1}, []):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                spec_ttl(spec, node_labels=invalid)

    def test_experiment_defaults_roundtrip_and_override(self):
        defaults = experiment_defaults()
        self.assertEqual(set(defaults), set(EXPERIMENTS))
        restored = ttl_model("experiment", export_ttl("experiments"))
        self.assertEqual(restored, defaults)
        baseline = run_experiment("E01")["checks"]
        self.assertEqual(run_experiment("E01", **restored["E01"])["checks"], baseline)
        for rate in tries(1, digits=(4, 5)):
            with self.subTest(rate=rate):
                text = f"@prefix f: <{FIELD}> .\n<urn:ffss:experiment:E01> f:rate {rate!r} .\n"
                out = run_experiment("E01", **ttl_model("experiment", text)["E01"])
                self.assertTrue(out["ok"])
                self.assertNotEqual(out["checks"], baseline)
        # Keep the independent default replay after all overrides to detect leakage.
        self.assertEqual(run_experiment("E01")["checks"], baseline)

    def test_constants_roundtrip_and_override_only_while_running(self):
        """🔢 実験が使う定数（竹・麺・カム表…）も TTL で。差し替えは回している間だけ、終われば元どおり。"""
        import json
        from ffss import BAMBOO, constant_models, constants_overridden, tunable_constants
        import ffss as ffss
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

    def test_variables_with_a_range_move_every_coefficient_that_names_them(self):
        """🎚 数の rdf:value を持つ主語は変数。値域（SHACL）の中ならどこでも組め、外は止める。0 に近い τ（ε）でも ⚖️ ±0。"""
        from fluidlib.moniac_engine import ttl_variables
        text = ("@prefix f: <urn:ffss:field:> .\n@prefix sh: <http://www.w3.org/ns/shacl#> .\n"
                "@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .\n@prefix ex: <urn:x:> .\n"
                "ex:eps rdf:value {eps!r} ; sh:minExclusive 0 ; sh:maxInclusive 1e-2 ; ex:note \"ε\"@ja .\n"
                "ex:p f:tau ex:eps ; f:direction \"forward\" .\nex:q f:tau ex:eps ; f:direction \"forward\" .\n"
                "ex:a ex:p ex:b ; ex:q ex:c ; f:volume 3 .\n<urn:ffss:spec> f:t_end 2 .\n")
        known = ttl_variables(text.format(eps=1e-9))
        self.assertEqual(known, {"urn:x:eps": {"value": 1e-9, "minExclusive": 0, "maxInclusive": 0.01, "range": "(0, 0.01]"}})
        rng = random.Random(6)
        picks = [round(rng.uniform(1, 9.99), 2) * 10.0 ** -rng.randint(3, 307) for _ in range(6)] + [1e-2, 5e-324]   # A×10^-N と両端
        for eps in picks:
            with self.subTest(eps=eps):
                spec = ttl_spec(text.format(eps=eps))
                self.assertEqual([ln["tau"] for ln in spec["links"]], [eps, eps])       # 1 か所の値が両方の弁に
                res = simulate(text.format(eps=eps))
                self.assertEqual(res["conservation_error_q"], 0)
                self.assertEqual(sum(res["volumes_q"].values()), 3 * ONE)
                self.assertLessEqual(res["volumes_q"]["urn:x:a"], 1)                    # ほぼ瞬時: 元の槽には 1 ulp も残らない程度
                self.assertLessEqual(abs(res["volumes_q"]["urn:x:b"] - res["volumes_q"]["urn:x:c"]), 1024)   # 同じ τ なら半分ずつ
        for eps in (0, 0.5, -1e-3):
            with self.subTest(eps=eps), self.assertRaisesRegex(ValueError, r"値域 \(0, 0\.01\] の外"):
                ttl_spec(text.format(eps=eps))
        with self.assertRaisesRegex(ValueError, "変数でない"):                                # 綴りの違う IRI・数でない rdf:value
            ttl_spec(text.format(eps=1e-9).replace("f:tau ex:eps ; f:direction \"forward\" .\nex:q", "f:tau ex:epss ; f:direction \"forward\" .\nex:q"))
        self.assertEqual(ttl_variables('<urn:x:n> <http://www.w3.org/1999/02/22-rdf-syntax-ns#value> "注記"@ja .'), {})
        closed = ttl_variables("<urn:x:k> <http://www.w3.org/1999/02/22-rdf-syntax-ns#value> 2 ; "
                               "<http://www.w3.org/ns/shacl#minInclusive> 1 ; <http://www.w3.org/ns/shacl#maxExclusive> 4 .")
        self.assertEqual(closed["urn:x:k"]["range"], "[1, 4)")

    def test_variable_range_describes_the_intersection_of_all_bounds(self):
        from fluidlib.moniac_engine import RDF_VALUE, SHACL, ttl_variables

        def definition(value, bounds):
            return f"<urn:x:k> <{RDF_VALUE}> {value} ; " + " ; ".join(
                f"<{SHACL + key}> {bound}" for key, bound in bounds.items()) + " ."

        cases = [
            ({"minInclusive": 1, "maxInclusive": 3}, "[1, 3]", (1, 2, 3), (0, 4)),
            ({"minExclusive": 1, "maxInclusive": 3}, "(1, 3]", (2, 3), (1, 4)),
            ({"minInclusive": 1, "maxExclusive": 3}, "[1, 3)", (1, 2), (0, 3)),
            ({"minExclusive": 1, "maxExclusive": 3}, "(1, 3)", (2,), (1, 3)),
            ({"minInclusive": 0, "minExclusive": 1, "maxInclusive": 3, "maxExclusive": 2.5},
             "(1, 2.5)", (2,), (1, 2.5)),
            ({"minInclusive": 1, "minExclusive": 0, "maxInclusive": 3, "maxExclusive": 4},
             "[1, 3]", (1, 2, 3), (0, 4)),
            ({"minInclusive": 1, "minExclusive": 1, "maxInclusive": 3, "maxExclusive": 3},
             "(1, 3)", (2,), (1, 3)),
            ({"minInclusive": 2, "maxInclusive": 2}, "[2, 2]", (2,), (1, 3)),
        ]
        for bounds, interval, inside, outside in cases:
            for value in inside:
                with self.subTest(bounds=bounds, value=value):
                    variable = ttl_variables(definition(value, bounds))["urn:x:k"]
                    self.assertEqual(variable["range"], interval)
                    self.assertEqual({key: variable[key] for key in bounds}, bounds)
            for value in outside:
                with self.subTest(bounds=bounds, value=value):
                    with self.assertRaises(ValueError) as error:
                        ttl_variables(definition(value, bounds))
                    self.assertIn(interval, str(error.exception))
        for bounds in ({"minInclusive": 3, "maxInclusive": 1}, {"minExclusive": 2, "maxInclusive": 2},
                       {"minInclusive": 2, "maxExclusive": 2}):
            with self.subTest(empty=bounds), self.assertRaises(ValueError):
                ttl_variables(definition(2, bounds))

    def test_nonfinite_variable_values_and_bounds_are_rejected(self):
        from fluidlib.moniac_engine import RDF_VALUE, SHACL, ttl_variables
        predicates = [RDF_VALUE] + [SHACL + name for name in
                                   ("minInclusive", "minExclusive", "maxInclusive", "maxExclusive")]
        nonfinite = ['"NaN"^^<http://www.w3.org/2001/XMLSchema#double>',
                     '"INF"^^<http://www.w3.org/2001/XMLSchema#double>',
                     '"-INF"^^<http://www.w3.org/2001/XMLSchema#double>', "1e999", "-1e999"]
        for predicate in predicates:
            for value in nonfinite:
                text = f"<urn:x:k> <{predicate}> {value} ."
                if predicate != RDF_VALUE:
                    text += f"\n<urn:x:k> <{RDF_VALUE}> 2 ."
                for reader in (ttl_variables, ttl_spec):
                    with self.subTest(reader=reader.__name__, predicate=predicate, value=value):
                        with self.assertRaisesRegex(ValueError, "有限"):
                            reader(text)  # An unused numeric variable must not silently disappear.

    def test_unequal_near_zero_tau_preserves_outlet_proportions(self):
        text = """@prefix f: <urn:ffss:field:> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix ex: <urn:x:> .
ex:fast rdf:value 1e-309 .
ex:slow rdf:value 2e-309 .
ex:p f:tau ex:fast ; f:direction "forward" .
ex:q f:tau ex:slow ; f:direction "forward" .
ex:a ex:p ex:b ; ex:q ex:c ; f:volume 3 .
<urn:ffss:spec> f:dt 1 ; f:t_end 1 .
"""
        res = simulate(text)
        values = res["volumes_q"]
        self.assertEqual(res["conservation_error_q"], 0)
        self.assertEqual(sum(values.values()), 3 * ONE)
        self.assertAlmostEqual(values["urn:x:b"] / ONE, 2.0, places=12)
        self.assertAlmostEqual(values["urn:x:c"] / ONE, 1.0, places=12)

    def test_any_model_field_can_name_a_variable(self):
        """🎚 ε に限らない: 任意の変数 x を、▶️ 実験の引数・🔢 定数・💴 の係数が名指しできる（値域の外・変数でない IRI は止める）。"""
        head = ("@prefix f: <urn:ffss:field:> .\n@prefix sh: <http://www.w3.org/ns/shacl#> .\n@prefix ex: <urn:x:> .\n"
                "@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .\n")
        for rate in tries(8, digits=(4, 4)):
            with self.subTest(rate=rate):
                text = (head + f"ex:x rdf:value {rate!r} ; sh:minInclusive 1e-4 ; sh:maxInclusive 1e-3 .\n"
                        "<urn:ffss:experiment:E01> f:rate ex:x .\n<urn:ffss:experiment:E02> f:rate ex:x .\n"
                        "<urn:ffss:constant:BAMBOO> f:size ex:x .\n<urn:ffss:hub:money> f:tau_arm ex:x .\n")
                self.assertEqual(ttl_model("experiment", text), {"E01": {"rate": rate}, "E02": {"rate": rate}})   # 1 つの変数を 2 つの実験が
                self.assertEqual(ttl_model("constant", text), {"BAMBOO": {"size": rate}})
                self.assertEqual(ttl_model("hub", text), {"money": {"tau_arm": rate}})
                self.assertEqual(run_experiment("E01", **ttl_model("experiment", text)["E01"])["checks"],
                                 run_experiment("E01", rate=rate)["checks"])
        outside = head + "ex:x rdf:value 5e-3 ; sh:minInclusive 1e-4 ; sh:maxInclusive 1e-3 .\n<urn:ffss:experiment:E01> f:rate ex:x .\n"
        with self.assertRaisesRegex(ValueError, r"値域 \[0\.0001, 0\.001\] の外"):
            ttl_model("experiment", outside)
        with self.assertRaisesRegex(ValueError, "変数でない"):
            ttl_model("experiment", head + "<urn:ffss:experiment:E01> f:rate ex:nope .\n")
        import contextlib, io, pathlib, tempfile
        with tempfile.TemporaryDirectory() as tmp:                                          # ⌨️ run --ttl でも同じ
            path = pathlib.Path(tmp) / "x.ttl"
            path.write_text(outside.replace("5e-3", "2.5e-4"), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["run", "E01", "--ttl", str(path)]), 0)
            path.write_text(outside, encoding="utf-8")
            err = io.StringIO()
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(err):
                main(["run", "E01", "--ttl", str(path)])
            self.assertIn("値域 [0.0001, 0.001] の外", err.getvalue())                      # traceback ではなく 1 行で

    def test_a_valve_whose_gain_sits_on_one_keeps_other_valves_bit_for_bit(self):
        """k がちょうど 1 に乗る弁（τ ≲ dt/34）は量子化前の dt/τ で分ける。乗らない弁だけの回路は今までと 1 ビットも変わらない。"""
        from fluidlib.moniac_engine import Network
        net = Network(dt=1.0)
        for name, volume in (("a", 3.0), ("b", 0.0), ("c", 0.0)):
            net.tank(name, area=1.0, volume=volume)
        fast, slow = net.valve("a", "b", tau=1e-3), net.valve("a", "c", tau=2.0)
        self.assertEqual(net.links[0]["k"], ONE)
        net.step(0)
        fast_rate, slow_rate = net._valve_rates([0, 1])
        self.assertEqual(fast_rate, 1000.0)                                               # dt/τ（k = 1 に乗った方）
        self.assertEqual(slow_rate, -math.log1p(-net.links[1]["k"] / ONE))                # −ln(1 − k)（今までどおり）
        for n in range(1, 4):
            net.step(n)
        self.assertEqual(net.total_q(), 3 * ONE)
        self.assertGreater(net.nodes["b"]["v"], 2000 * net.nodes["c"]["v"] // 2)          # ほとんどが速い弁へ

    def test_one_relation_pipe_takes_its_own_coefficient(self):
        """🎛 f:law なしの <urn:ffss:link:…> は、その向きの関係の管 1 本だけを述語の係数の上で変える（逆向き・ほかの管は述語のまま）。"""
        head = ("@prefix ex: <urn:example:> .\n@prefix f: <urn:ffss:field:> .\n"
                "ex:r f:tau 2 .\nex:A ex:r ex:B , ex:C .\nex:A f:volume 3 .\n<urn:ffss:spec> f:dt 0.5 ; f:t_end 20 .\n")
        for tau in tries(3, digits=(-1, 1)):
            with self.subTest(tau=tau):
                spec = ttl_spec(head + f"<urn:ffss:link:A-B> f:src ex:A ; f:dst ex:B ; f:tau {tau!r} .\n")
                taus = {(ln["src"][-1], ln["dst"][-1]): ln["tau"] for ln in spec["links"]}
                self.assertEqual(taus, {("A", "B"): tau, ("B", "A"): 2, ("A", "C"): 2, ("C", "A"): 2})
                self.assertTrue(all(ln["law"] == "valve" for ln in spec["links"]))
                self.assertEqual(ttl_spec(spec_ttl(spec)), spec)                         # 📜 書き出すと管ごとの係数
                self.assertEqual(simulate(head + f"<urn:ffss:link:A-B> f:src ex:A ; f:dst ex:B ; f:tau {tau!r} .\n")["conservation_error_q"], 0)
        with self.assertRaisesRegex(ValueError, "関係（述語の管）がない"):
            ttl_spec(head + "<urn:ffss:link:B-C> f:src ex:B ; f:dst ex:C ; f:tau 1 .\n")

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
