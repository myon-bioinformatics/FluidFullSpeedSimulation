"""ffss: quiz packs, category attachment, and open-simulation links."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

from fluidlib.moniac_engine import case_views
from fluidlib.quiz_contract import (
    SCHEMA,
    attach_quiz_to_categories,
    classify_ffss,
    dump_quiz_toon,
    dump_quiz_ui_toon,
    load_quiz,
    parse_ffss_toon,
    quiz_from_markdown,
    quiz_ui_payload,
    simulation_open,
    validate_quiz,
)

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "docs/examples/pharmacist-exam-quiz.toon"
CIRCUIT = {
    "quantity": "volume",
    "unit": "charge",
    "observe": "capacitor",
    "node_labels": {"capacitor": "コンデンサ", "ground": "大地"},
    "circuit": {
        "dt": 1,
        "t_end": 10,
        "tanks": [{"name": "capacitor", "area": 1, "volume": 100}, {"name": "ground", "area": 1, "volume": 0}],
        "links": [{"law": "valve", "src": "capacitor", "dst": "ground", "tau": 2, "delay": 0}],
    },
    "cases": [{"label": "RC = 2", "openings": [1]}],
}
CATEGORIES = [
    {"id": "health", "label": "生命・医療", "members": ["oral-dose"]},
    {"id": "study", "label": "資格・学習", "members": [
        "how-to-write", "pharmacist-exam-formulas", "nursing-exam-formulas",
        "care-worker-exam-formulas", "nursery-teacher-exam-formulas", "civil-service-exam-formulas",
    ]},
]


class QuizContractTests(unittest.TestCase):
    def test_example_pack_round_trips_and_opens_with_parameters(self):
        pack = load_quiz(EXAMPLE)
        self.assertEqual(pack["schema"], SCHEMA)
        self.assertEqual(pack["id"], "pharmacist-exam-quiz")
        self.assertEqual(pack["category"], "study")
        self.assertEqual([item["id"] for item in pack["items"]],
                         ["dilution-c1v1", "half-life-double", "henderson-form"])
        dumped = dump_quiz_toon(pack)
        kind, again = parse_ffss_toon(dumped)
        self.assertEqual(kind, "quiz")
        self.assertEqual(again, pack)
        # The explanation itself uses an en dash; accept both authored spellings, not arbitrary strings.
        text_answer = pack["items"][2]["answer"]
        self.assertEqual(text_answer, ["Henderson-Hasselbalch", "Henderson–Hasselbalch"])
        self.assertIn(text_answer[1], pack["items"][2]["explanation"])
        self.assertNotIn("Henderson", text_answer)
        dilution = pack["items"][0]
        opened = simulation_open(dilution)
        self.assertEqual(opened["case"], "dilution")
        self.assertEqual(opened["model"], "ffss-concentration")
        self.assertEqual(opened["params"]["c1_mg_ml"], 10)
        self.assertIn("case=dilution", opened["href"])
        self.assertIn("model=ffss-concentration", opened["href"])
        self.assertIn("c1_mg_ml=10", opened["href"])
        half = pack["items"][1]
        self.assertEqual(half["answer"], "double")
        opened_half = simulation_open(half)
        self.assertEqual(opened_half["case"], "oral-dose")
        self.assertEqual(opened_half["params"], {"half_life_h": 8})
        self.assertIn("half_life_h=8", opened_half["href"])
        listed = simulation_open({"id": "x", "case": "oral-dose", "conditions": {"openings": [1, 0.5]}})
        self.assertIn("openings=%5B1%2C0.5%5D", listed["href"])
        views = case_views({key: half["open"]["circuit"][key]
                            for key in half["open"]["circuit"] if key != "checkpoints"})
        self.assertEqual({case["conservation_error_q"] for case in views["simulation"]["cases"]}, {0})

    def test_circuit_fence_stays_a_circuit(self):
        self.assertEqual(classify_ffss(CIRCUIT), "circuit")
        kind, block = parse_ffss_toon(
            "ffss:\n  quantity: volume\n  unit: charge\n  observe: capacitor\n"
            "  node_labels:\n    capacitor: コンデンサ\n    ground: 大地\n"
            "  circuit:\n    dt: 1\n    t_end: 10\n"
            "    tanks[2]{name,area,volume}:\n      capacitor,1,100\n      ground,1,0\n"
            "    links[1]{law,src,dst,tau,delay}:\n      valve,capacitor,ground,2,0\n"
            "  cases[1]:\n    - label: RC = 2\n      openings[1]: 1\n"
        )
        self.assertEqual(kind, "circuit")
        self.assertEqual(block["observe"], "capacitor")
        self.assertEqual(case_views(CIRCUIT)["simulation"]["cases"][0]["conservation_error_q"], 0)
        with self.assertRaises(ValueError):
            case_views({**CIRCUIT, "schema": SCHEMA, "items": []})
        with self.assertRaises(ValueError):
            classify_ffss({"schema": "other"})

    def test_markdown_reads_quiz_and_leaves_circuit_fences(self):
        text = (
            "# note\n\n```toon\nffss:\n  quantity: volume\n  unit: charge\n  observe: capacitor\n"
            "  node_labels:\n    capacitor: コンデンサ\n    ground: 大地\n  circuit:\n    dt: 1\n    t_end: 2\n"
            "    tanks[2]{name,area,volume}:\n      capacitor,1,100\n      ground,1,0\n"
            "    links[1]{law,src,dst,tau,delay}:\n      valve,capacitor,ground,2,0\n"
            "  cases[1]:\n    - label: RC = 2\n      openings[1]: 1\n```\n\n"
            "```toon\n" + EXAMPLE.read_text(encoding="utf-8") + "```\n"
        )
        packs = quiz_from_markdown(text)
        self.assertEqual(len(packs), 1)
        self.assertEqual(packs[0]["id"], "pharmacist-exam-quiz")

    def test_categories_keep_existing_members_and_append_the_pack(self):
        pack = load_quiz(EXAMPLE)
        attached = attach_quiz_to_categories(CATEGORIES, pack)
        study = next(row for row in attached if row["id"] == "study")
        self.assertEqual(study["members"][:6], CATEGORIES[1]["members"])
        self.assertEqual(study["members"][-1], "pharmacist-exam-quiz")
        self.assertEqual(attached[0]["members"], ["oral-dose"])
        self.assertEqual(set(study), {"id", "label", "members"})
        with self.assertRaises(ValueError):
            attach_quiz_to_categories(CATEGORIES, {**pack, "category": "missing"})
        with self.assertRaises(ValueError):
            attach_quiz_to_categories(CATEGORIES, {**pack, "id": "how-to-write"})

    def test_ui_payload_is_json_and_keeps_answers_for_grading(self):
        payload = quiz_ui_payload(load_quiz(EXAMPLE))
        encoded = json.dumps(payload, ensure_ascii=False)
        restored = json.loads(encoded)
        self.assertEqual(restored["items"][0]["answer"]["value"], 2)
        self.assertTrue(restored["items"][0]["open"]["href"].startswith("#simulation?"))
        self.assertEqual(restored["items"][2]["format"], "text")

    def test_rejects_broken_items(self):
        pack = load_quiz(EXAMPLE)
        bad_choice = json.loads(json.dumps(pack))
        bad_choice["items"][1]["answer"] = "missing"
        with self.assertRaises(ValueError):
            validate_quiz(bad_choice)
        unknown_model = json.loads(json.dumps(pack))
        unknown_model["items"][0]["model"] = "ffss-not-a-model"
        with self.assertRaises(ValueError):
            validate_quiz(unknown_model)
        extra = json.loads(json.dumps(pack))
        extra["items"][0]["screen"] = "quiz"
        with self.assertRaises(ValueError):
            validate_quiz(extra)
        numeric = json.loads(json.dumps(pack))
        numeric["items"][0]["choices"] = [{"id": "a", "text": "A"}, {"id": "b", "text": "B"}]
        with self.assertRaises(ValueError):
            validate_quiz(numeric)

    def test_cli_validates_the_example_pack(self):
        result = subprocess.run(
            [sys.executable, "-S", str(ROOT / "ffss.py"), "quiz", str(EXAMPLE), "--json"],
            check=False, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["id"], "pharmacist-exam-quiz")
        self.assertEqual(len(payload["items"]), 3)
        plain = subprocess.run(
            [sys.executable, "-S", str(ROOT / "ffss.py"), "quiz", str(EXAMPLE)],
            check=False, capture_output=True, text=True,
        )
        self.assertEqual(plain.returncode, 0, plain.stderr)
        self.assertIn("pharmacist-exam-quiz", plain.stdout)

    def test_generated_ui_toon_is_the_canonical_payload(self):
        from fluidlib.quiz_contract import _toon

        pack = load_quiz(EXAMPLE)
        encoded = dump_quiz_ui_toon(pack)
        self.assertEqual(_toon().parse_toon(encoded), {"ffss_quiz_ui": quiz_ui_payload(pack)})
        self.assertEqual((ROOT / "docs/quiz-ui.toon").read_bytes(), encoded.encode("utf-8"))
        with self.assertRaises(ValueError):
            parse_ffss_toon(encoded)
        for flags in (["--toon"], ["--json", "--toon"]):
            result = subprocess.run(
                [sys.executable, "-S", str(ROOT / "ffss.py"), "quiz", str(EXAMPLE), *flags],
                check=False, capture_output=True,
            )
            if flags == ["--toon"]:
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, encoded.encode("utf-8"))
            else:
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b"")

    def test_reserved_param_keys_are_rejected(self):
        pack = load_quiz(EXAMPLE)
        for key in ("case", "model", "experiment"):
            bad = json.loads(json.dumps(pack))
            bad["items"][0]["conditions"][key] = "evil"
            with self.assertRaises(ValueError):
                validate_quiz(bad)
            opened = json.loads(json.dumps(pack))
            opened["items"][1]["open"]["params"][key] = "evil"
            with self.assertRaises(ValueError):
                validate_quiz(opened)
        href = simulation_open(pack["items"][0])["href"]
        self.assertEqual(href.count("case="), 1)
        self.assertNotIn("case=evil", href)
        with self.assertRaises(ValueError):
            simulation_open({"id": "x", "case": "oral-dose", "conditions": {"case": "evil"}})

    def test_href_distinguishes_strings_lists_and_rejects_nested_lists(self):
        pack = load_quiz(EXAMPLE)
        string_item = json.loads(json.dumps(pack["items"][0]))
        string_item["conditions"] = {"label": "a,b"}
        list_item = json.loads(json.dumps(pack["items"][0]))
        list_item["conditions"] = {"label": ["a", "b"]}
        string_href = simulation_open(validate_quiz({**pack, "items": [string_item]})["items"][0])["href"]
        list_href = simulation_open(validate_quiz({**pack, "items": [list_item]})["items"][0])["href"]
        self.assertIn("label=a%2Cb", string_href)
        self.assertIn("label=%5B%22a%22%2C%22b%22%5D", list_href)
        self.assertNotEqual(string_href, list_href)
        nested = json.loads(json.dumps(pack))
        nested["items"][0]["conditions"]["grid"] = [[1, 2], [3]]
        with self.assertRaises(ValueError):
            validate_quiz(nested)
        flat = json.loads(json.dumps(pack))
        flat["items"][0]["conditions"]["grid"] = [1, 2, 3]
        self.assertEqual(validate_quiz(flat)["items"][0]["conditions"]["grid"], [1, 2, 3])

    def test_model_must_be_a_string_and_cli_exits_2(self):
        pack = load_quiz(EXAMPLE)
        listed = json.loads(json.dumps(pack))
        listed["items"][0]["model"] = ["ffss-concentration"]
        with self.assertRaises(ValueError):
            validate_quiz(listed)
        mapped = json.loads(json.dumps(pack))
        mapped["items"][1]["open"]["model"] = {"id": "ffss-pk"}
        with self.assertRaises(ValueError):
            validate_quiz(mapped)
        with tempfile_dir() as folder:
            path = folder / "bad-model.toon"
            path.write_text(
                "ffss:\n  schema: ffss-quiz/1\n  id: bad-model\n  category: study\n"
                "  title: bad\n  items[1]:\n    - id: q1\n      format: text\n"
                "      prompt: x\n      answer: y\n      explanation: z\n"
                "      model[1]: ffss-concentration\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, "-S", str(ROOT / "ffss.py"), "quiz", str(path)],
                check=False, capture_output=True, text=True,
            )
        self.assertEqual(result.returncode, 2)
        self.assertIn("error:", result.stderr)
        self.assertNotIn("TypeError", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_rejects_invalid_pack_item_and_open_shapes(self):
        pack = load_quiz(EXAMPLE)
        cases = []
        bad_schema = json.loads(json.dumps(pack))
        bad_schema["schema"] = "ffss-quiz/2"
        cases.append(bad_schema)
        extra_pack = json.loads(json.dumps(pack))
        extra_pack["screen"] = "quiz"
        cases.append(extra_pack)
        empty_items = json.loads(json.dumps(pack))
        empty_items["items"] = []
        cases.append(empty_items)
        bad_id = json.loads(json.dumps(pack))
        bad_id["id"] = "Pharmacist"
        cases.append(bad_id)
        blank_title = json.loads(json.dumps(pack))
        blank_title["title"] = "  "
        cases.append(blank_title)
        dup = json.loads(json.dumps(pack))
        dup["items"][1]["id"] = dup["items"][0]["id"]
        cases.append(dup)
        bad_format = json.loads(json.dumps(pack))
        bad_format["items"][0]["format"] = "essay"
        cases.append(bad_format)
        no_choices = json.loads(json.dumps(pack))
        del no_choices["items"][1]["choices"]
        cases.append(no_choices)
        one_choice = json.loads(json.dumps(pack))
        one_choice["items"][1]["choices"] = [{"id": "double", "text": "2倍になる"}]
        cases.append(one_choice)
        bad_choice_row = json.loads(json.dumps(pack))
        bad_choice_row["items"][1]["choices"][0] = {"id": "half"}
        cases.append(bad_choice_row)
        repeat_choice = json.loads(json.dumps(pack))
        repeat_choice["items"][1]["choices"][1]["id"] = "half"
        cases.append(repeat_choice)
        multi = json.loads(json.dumps(pack))
        multi["items"][1]["format"] = "multi"
        multi["items"][1]["answer"] = ["double", "half"]
        self.assertEqual(validate_quiz(multi)["items"][1]["answer"], ["double", "half"])
        empty_multi = json.loads(json.dumps(multi))
        empty_multi["items"][1]["answer"] = []
        cases.append(empty_multi)
        bad_multi = json.loads(json.dumps(multi))
        bad_multi["items"][1]["answer"] = ["double", "missing"]
        cases.append(bad_multi)
        text_list = json.loads(json.dumps(pack))
        text_list["items"][2]["answer"] = ["Henderson-Hasselbalch", "ヘンダーソン"]
        self.assertEqual(validate_quiz(text_list)["items"][2]["answer"][1], "ヘンダーソン")
        bad_numeric = json.loads(json.dumps(pack))
        bad_numeric["items"][0]["answer"] = {"value": 2, "extra": 1}
        cases.append(bad_numeric)
        inf_numeric = json.loads(json.dumps(pack))
        inf_numeric["items"][0]["answer"]["value"] = float("inf")
        cases.append(inf_numeric)
        neg_tol = json.loads(json.dumps(pack))
        neg_tol["items"][0]["answer"]["tolerance"] = -1
        cases.append(neg_tol)
        empty_hints = json.loads(json.dumps(pack))
        empty_hints["items"][0]["hints"] = []
        cases.append(empty_hints)
        repeat_tags = json.loads(json.dumps(pack))
        repeat_tags["items"][0]["tags"] = ["薬剤師", "薬剤師"]
        cases.append(repeat_tags)
        bad_diff = json.loads(json.dumps(pack))
        bad_diff["items"][0]["difficulty"] = "expert"
        cases.append(bad_diff)
        bad_case = json.loads(json.dumps(pack))
        bad_case["items"][0]["case"] = "Circuit_0"
        cases.append(bad_case)
        empty_params = json.loads(json.dumps(pack))
        empty_params["items"][0]["conditions"] = {}
        self.assertEqual(validate_quiz(empty_params)["items"][0]["conditions"], {})
        bad_param_key = json.loads(json.dumps(pack))
        bad_param_key["items"][0]["conditions"] = {"": 1}
        cases.append(bad_param_key)
        bool_param = json.loads(json.dumps(pack))
        bool_param["items"][0]["conditions"]["flag"] = True
        cases.append(bool_param)
        empty_list = json.loads(json.dumps(pack))
        empty_list["items"][0]["conditions"]["openings"] = []
        cases.append(empty_list)
        dict_param = json.loads(json.dumps(pack))
        dict_param["items"][0]["conditions"]["obj"] = {"a": 1}
        cases.append(dict_param)
        bad_open = json.loads(json.dumps(pack))
        bad_open["items"][0]["open"] = {"params": {"x": 1}}
        cases.append(bad_open)
        extra_open = json.loads(json.dumps(pack))
        extra_open["items"][0]["open"] = {"case": "oral-dose", "href": "#x"}
        cases.append(extra_open)
        bad_experiment = json.loads(json.dumps(pack))
        bad_experiment["items"][0]["open"] = {"experiment": "tank"}
        cases.append(bad_experiment)
        good_experiment = json.loads(json.dumps(pack))
        good_experiment["items"][2]["open"] = {"experiment": "E34", "params": {"dose_mg": 100}}
        opened = validate_quiz(good_experiment)["items"][2]
        self.assertEqual(simulation_open(opened)["experiment"], "E34")
        self.assertIn("experiment=E34", simulation_open(opened)["href"])
        circuit_only = {
            "id": "circuit-only",
            "format": "text",
            "prompt": "回路を開け",
            "answer": "ok",
            "explanation": "回路だけを参照する",
            "circuit": CIRCUIT,
        }
        circuit_pack = validate_quiz({
            "schema": SCHEMA, "id": "circuit-quiz", "category": "study",
            "title": "回路", "items": [circuit_only],
        })
        opened_circuit = simulation_open(circuit_pack["items"][0])
        self.assertEqual(opened_circuit["href"], "#simulation")
        self.assertEqual(opened_circuit["circuit"]["observe"], "capacitor")
        bad_circuit = json.loads(json.dumps(circuit_only))
        bad_circuit["circuit"] = {"observe": "capacitor"}
        cases.append({
            "schema": SCHEMA, "id": "circuit-quiz", "category": "study",
            "title": "回路", "items": [bad_circuit],
        })
        bad_checkpoints = json.loads(json.dumps(circuit_only))
        bad_checkpoints["circuit"] = {**CIRCUIT, "checkpoints": [2, 1]}
        cases.append({
            "schema": SCHEMA, "id": "circuit-quiz", "category": "study",
            "title": "回路", "items": [bad_checkpoints],
        })
        missing_step = json.loads(json.dumps(circuit_only))
        missing_step["circuit"] = {**CIRCUIT, "checkpoints": [99]}
        cases.append({
            "schema": SCHEMA, "id": "circuit-quiz", "category": "study",
            "title": "回路", "items": [missing_step],
        })
        with_note = json.loads(json.dumps(pack))
        with_note["note"] = "注意"
        self.assertEqual(validate_quiz(with_note)["note"], "注意")
        for row in cases:
            with self.subTest(row=row.get("id"), keys=sorted(row)):
                with self.assertRaises(ValueError):
                    validate_quiz(row)
        with self.assertRaises(ValueError):
            validate_quiz(["not", "a", "pack"])
        with self.assertRaises(ValueError):
            classify_ffss("ffss")
        with self.assertRaises(ValueError):
            simulation_open("item")
        with self.assertRaises(ValueError):
            simulation_open({"id": "lonely", "prompt": "x"})

    def test_load_parse_markdown_and_category_rejections(self):
        raw = EXAMPLE.read_text(encoding="utf-8")
        kind, value = parse_ffss_toon(raw)
        self.assertEqual(kind, "quiz")
        self.assertEqual(value["id"], "pharmacist-exam-quiz")
        bare = "\n".join(line[2:] if line.startswith("  ") else line for line in raw.splitlines()[1:])
        kind, bare_pack = parse_ffss_toon(bare)
        self.assertEqual(kind, "quiz")
        self.assertEqual(bare_pack["id"], "pharmacist-exam-quiz")
        with tempfile_dir() as folder:
            circuit_path = folder / "circuit.toon"
            circuit_path.write_text(
                "ffss:\n  quantity: volume\n  unit: charge\n  observe: capacitor\n"
                "  node_labels:\n    capacitor: コンデンサ\n    ground: 大地\n"
                "  circuit:\n    dt: 1\n    t_end: 10\n"
                "    tanks[2]{name,area,volume}:\n      capacitor,1,100\n      ground,1,0\n"
                "    links[1]{law,src,dst,tau,delay}:\n      valve,capacitor,ground,2,0\n"
                "  cases[1]:\n    - label: RC = 2\n      openings[1]: 1\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_quiz(circuit_path)
            md_path = folder / "quiz.md"
            md_path.write_text("# note\n\n```toon\n" + raw + "```\n", encoding="utf-8")
            self.assertEqual(load_quiz(md_path)["id"], "pharmacist-exam-quiz")
            empty_md = folder / "empty.md"
            empty_md.write_text("# none\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_quiz(empty_md)
            two_md = folder / "two.md"
            two_md.write_text("```toon\n" + raw + "```\n```toon\n" + raw + "```\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_quiz(two_md)
        self.assertEqual(quiz_from_markdown("```toon\nframes:\n  title: x\n```\n"), [])
        with self.assertRaises(ValueError):
            attach_quiz_to_categories([], load_quiz(EXAMPLE))
        with self.assertRaises(ValueError):
            attach_quiz_to_categories([{"id": "study", "label": "資格", "members": ["how-to-write", "how-to-write"]}], load_quiz(EXAMPLE))
        with self.assertRaises(ValueError):
            attach_quiz_to_categories([{"id": "study", "label": "", "members": ["how-to-write"]}], load_quiz(EXAMPLE))
        with self.assertRaises(ValueError):
            attach_quiz_to_categories(
                [{"id": "study", "label": "資格", "members": ["how-to-write"]},
                 {"id": "study", "label": "学習", "members": ["pharmacist-exam-formulas"]}],
                load_quiz(EXAMPLE),
            )
        opened = simulation_open({
            "id": "scaled",
            "case": "oral-dose",
            "conditions": {"ratio": 2.0, "name": "水 槽"},
        })
        self.assertIn("ratio=2", opened["href"])
        self.assertIn("name=", opened["href"])
        filled = simulation_open({"id": "from-item", "model": "ffss-pk", "circuit": CIRCUIT})
        self.assertEqual(filled["model"], "ffss-pk")
        self.assertEqual(filled["circuit"]["observe"], "capacitor")
        pack = load_quiz(EXAMPLE)
        no_unit = json.loads(json.dumps(pack))
        no_unit["items"][0]["answer"] = {"value": 2}
        self.assertEqual(validate_quiz(no_unit)["items"][0]["answer"], {"value": 2})
        conditions_not_dict = json.loads(json.dumps(pack))
        conditions_not_dict["items"][0]["conditions"] = ["x"]
        with self.assertRaises(ValueError):
            validate_quiz(conditions_not_dict)
        inherit_model = json.loads(json.dumps(pack))
        inherit_model["items"][0]["open"] = {"case": "pharmacist-exam-formulas"}
        self.assertEqual(validate_quiz(inherit_model)["items"][0]["open"]["model"], "ffss-concentration")
        plain = {
            "schema": SCHEMA, "id": "plain-quiz", "category": "study", "title": "参照なし",
            "items": [{
                "id": "plain", "format": "text", "prompt": "名前は", "answer": "水",
                "explanation": "参照しない",
            }],
        }
        payload = quiz_ui_payload(plain)
        self.assertNotIn("open", payload["items"][0])
        self.assertNotIn("note", payload)


def tempfile_dir():
    import tempfile

    class Folder:
        def __enter__(self):
            self._tmp = tempfile.TemporaryDirectory()
            return Path(self._tmp.name)

        def __exit__(self, *exc):
            self._tmp.cleanup()

    return Folder()


if __name__ == "__main__":
    unittest.main()
