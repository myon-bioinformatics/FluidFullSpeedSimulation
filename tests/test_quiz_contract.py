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
    {"id": "health", "label": "生命・医療", "members": ["circuit-0"]},
    {"id": "study", "label": "資格・学習", "members": [
        "circuit-4", "pharmacist-exam-formulas", "nursing-exam-formulas",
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
        dilution = pack["items"][0]
        opened = simulation_open(dilution)
        self.assertEqual(opened["case"], "pharmacist-exam-formulas")
        self.assertEqual(opened["model"], "ffss-concentration")
        self.assertEqual(opened["params"]["c1_mg_ml"], 10)
        self.assertIn("case=pharmacist-exam-formulas", opened["href"])
        self.assertIn("model=ffss-concentration", opened["href"])
        self.assertIn("c1_mg_ml=10", opened["href"])
        half = pack["items"][1]
        self.assertEqual(half["answer"], "double")
        opened_half = simulation_open(half)
        self.assertEqual(opened_half["case"], "circuit-0")
        self.assertEqual(opened_half["params"]["openings"], [1, 0.5])
        self.assertIn("openings=1,0.5", opened_half["href"])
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
        self.assertEqual(attached[0]["members"], ["circuit-0"])
        self.assertEqual(set(study), {"id", "label", "members"})
        with self.assertRaises(ValueError):
            attach_quiz_to_categories(CATEGORIES, {**pack, "category": "missing"})
        with self.assertRaises(ValueError):
            attach_quiz_to_categories(CATEGORIES, {**pack, "id": "circuit-4"})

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


if __name__ == "__main__":
    unittest.main()
