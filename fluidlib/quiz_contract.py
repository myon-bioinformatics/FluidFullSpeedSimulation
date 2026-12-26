"""Quiz data contract for ``ffss:`` TOON, workshop ``categories``, and model references.

Existing circuit fences stay ``ffss:`` blocks that ``case_views`` already runs.
A quiz pack is the same fence head with ``schema: ffss-quiz/1``. Workshop
category rows keep ``{id, label, members}``; a pack ``id`` is a slug that can
join ``members`` of the named category. Each item may name a model graph,
a workshop case, conditions, and an ``open`` target so an explanation can
reopen the simulation with those parameters.

The generic quiz UI (PySaiyanWeBoo) consumes ``quiz_ui_payload``. Formula
algebra stays in Aoi. This module validates the pack and builds the open link.
"""

from __future__ import annotations

import json
import math
import re
from functools import cache
from pathlib import Path
from urllib.parse import urlencode

from fluidlib import load_cli_args
from fluidlib.moniac_engine import CASE_KEYS, case_views

__all__ = [
    "SCHEMA",
    "attach_quiz_to_categories",
    "classify_ffss",
    "dump_quiz_toon",
    "dump_quiz_ui_toon",
    "load_quiz",
    "parse_ffss_toon",
    "quiz_from_markdown",
    "quiz_ui_payload",
    "simulation_open",
    "validate_quiz",
]

SCHEMA = "ffss-quiz/1"
SLUG = re.compile(r"[a-z][a-z0-9-]*")
EXPERIMENT = re.compile(r"E[0-9]{2}")
FORMATS = ("choice", "multi", "numeric", "text")
DIFFICULTIES = ("easy", "medium", "hard")
PACK_REQUIRED = {"schema", "id", "category", "title", "items"}
PACK_OPTIONAL = {"note"}
ITEM_REQUIRED = {"id", "format", "prompt", "answer", "explanation"}
ITEM_OPTIONAL = {"hints", "choices", "model", "case", "conditions", "tags", "difficulty", "open", "circuit"}
OPEN_KEYS = {"case", "model", "experiment", "params", "circuit"}
RESERVED_PARAM_KEYS = {"case", "model", "experiment"}
CIRCUIT_KEYS = CASE_KEYS | {"x", "label", "scale", "checkpoints"}
CATEGORY_KEYS = {"id", "label", "members"}
ROOT = Path(__file__).resolve().parents[1]


@cache
def _toon():
    """Ironmate parse_toon / dump_toon, the same reader ``guide_tables`` uses."""
    return load_cli_args().load_vendored("fluidfullspeedsimulation_json_structure", ROOT / "vendor/json_structure.py")


@cache
def model_ids() -> frozenset[str]:
    """Canonical simulation model graph names from ``simulation_model_graph.models``."""
    from fluidlib.simulation_model_graph import models

    return frozenset(row["name"] for row in models())


def _slug(value, name):
    if not isinstance(value, str) or not SLUG.fullmatch(value):
        raise ValueError(f"{name} must be a slug [a-z][a-z0-9-]*: {value!r}")
    return value


def _text(value, name):
    if not isinstance(value, str) or not value.strip() or not value.isprintable():
        raise ValueError(f"{name} must be a nonempty single-line string")
    return value


def _finite(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    return value


def _string_list(value, name, *, unique=False):
    if not isinstance(value, list) or not value:
        raise ValueError(f"{name} must be a nonempty list")
    out = [_text(item, f"{name}[]") for item in value]
    if unique and len(set(out)) != len(out):
        raise ValueError(f"{name} must not repeat")
    return out


def _params(value, name):
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be an object")
    out = {}
    for key, item in value.items():
        if not isinstance(key, str) or not key.strip() or not key.isprintable():
            raise ValueError(f"{name} keys must be nonempty single-line strings")
        if key in RESERVED_PARAM_KEYS:
            raise ValueError(f"{name} must not use reserved key {key!r}")
        out[key] = _param_value(item, f"{name}.{key}")
    return out


def _param_scalar(value, name):
    if isinstance(value, bool) or value is None:
        raise ValueError(f"{name} must be a number, string, or list of those")
    if isinstance(value, (int, float)):
        return _finite(value, name)
    if isinstance(value, str):
        return _text(value, name)
    raise ValueError(f"{name} must be a number, string, or list of those")


def _param_value(value, name):
    if isinstance(value, list):
        if not value:
            raise ValueError(f"{name} must be a nonempty list")
        if any(isinstance(item, list) for item in value):
            raise ValueError(f"{name} must not nest lists")
        return [_param_scalar(item, f"{name}[]") for item in value]
    return _param_scalar(value, name)


def _model_id(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a simulation model graph name")
    if value not in model_ids():
        raise ValueError(f"{name} is not a simulation model graph: {value!r}")
    return value


def _circuit(block, name):
    """Accept an existing ``ffss:`` circuit, including github.io ``checkpoints``."""
    if not isinstance(block, dict) or not CASE_KEYS <= block.keys() <= CIRCUIT_KEYS:
        raise ValueError(f"{name} must be an ffss circuit block")
    checkpoints = block.get("checkpoints", [])
    if "checkpoints" in block and (
            not isinstance(checkpoints, list) or not checkpoints
            or any(type(step) is not int or step < 0 for step in checkpoints)
            or sorted(set(checkpoints)) != checkpoints):
        raise ValueError(f"{name} checkpoints must list distinct nonnegative steps in order")
    runnable = {key: block[key] for key in block if key != "checkpoints"}
    views = case_views(runnable)
    if checkpoints:
        observed = set(views["simulation"]["cases"][0]["step"])
        if not set(checkpoints) <= observed:
            raise ValueError(f"{name} checkpoints must reference observed steps")
    return block


def classify_ffss(value):
    """Return ``circuit`` or ``quiz`` for one parsed ``ffss:`` value."""
    if not isinstance(value, dict):
        raise ValueError("ffss requires a circuit or quiz block")
    if value.get("schema") == SCHEMA:
        return "quiz"
    if CASE_KEYS <= value.keys() <= CIRCUIT_KEYS:
        return "circuit"
    raise ValueError("ffss block is neither a circuit nor an ffss-quiz/1 pack")


def _choices(value, name):
    if not isinstance(value, list) or len(value) < 2:
        raise ValueError(f"{name} must list at least two choices")
    ids, rows = [], []
    for index, row in enumerate(value):
        if not isinstance(row, dict) or set(row) != {"id", "text"}:
            raise ValueError(f"{name}[{index}] needs id and text")
        choice_id = _slug(row["id"], f"{name}[{index}].id")
        if choice_id in ids:
            raise ValueError(f"{name} repeats id {choice_id!r}")
        ids.append(choice_id)
        rows.append({"id": choice_id, "text": _text(row["text"], f"{name}[{index}].text")})
    return rows, ids


def _answer(fmt, answer, choice_ids, name):
    if fmt == "choice":
        choice = _slug(answer, name) if isinstance(answer, str) else None
        if choice not in choice_ids:
            raise ValueError(f"{name} must be one choice id")
        return choice
    if fmt == "multi":
        if not isinstance(answer, list) or not answer:
            raise ValueError(f"{name} must list one or more choice ids")
        picked = [_slug(item, f"{name}[]") for item in answer]
        if len(set(picked)) != len(picked) or not set(picked) <= set(choice_ids):
            raise ValueError(f"{name} must be distinct ids from choices")
        return picked
    if fmt == "numeric":
        if not isinstance(answer, dict) or set(answer) - {"value", "unit", "tolerance"} or "value" not in answer:
            raise ValueError(f"{name} needs value and optional unit, tolerance")
        out = {"value": _finite(answer["value"], f"{name}.value")}
        if "unit" in answer:
            out["unit"] = _text(answer["unit"], f"{name}.unit")
        if "tolerance" in answer:
            tolerance = _finite(answer["tolerance"], f"{name}.tolerance")
            if tolerance < 0:
                raise ValueError(f"{name}.tolerance must be >= 0")
            out["tolerance"] = tolerance
        return out
    if isinstance(answer, str):
        return _text(answer, name)
    return _string_list(answer, name, unique=True)


def _open(value, item, name):
    if not isinstance(value, dict) or not value or set(value) - OPEN_KEYS:
        raise ValueError(f"{name} takes case, model, experiment, params and circuit")
    out = {}
    if "case" in value:
        out["case"] = _slug(value["case"], f"{name}.case")
    if "model" in value:
        out["model"] = _model_id(value["model"], f"{name}.model")
    if "experiment" in value:
        experiment = value["experiment"]
        if not isinstance(experiment, str) or not EXPERIMENT.fullmatch(experiment):
            raise ValueError(f"{name}.experiment must be an FFSS experiment id such as E34")
        out["experiment"] = experiment
    if "params" in value:
        out["params"] = _params(value["params"], f"{name}.params")
    if "circuit" in value:
        out["circuit"] = _circuit(value["circuit"], f"{name}.circuit")
    if not ({"case", "model", "experiment", "circuit"} & out.keys()):
        raise ValueError(f"{name} needs case, model, experiment or circuit")
    if "case" not in out and item.get("case"):
        out["case"] = item["case"]
    if "model" not in out and item.get("model"):
        out["model"] = item["model"]
    return out


def _item(row, index, seen):
    name = f"items[{index}]"
    if not isinstance(row, dict) or not ITEM_REQUIRED <= row.keys() <= ITEM_REQUIRED | ITEM_OPTIONAL:
        raise ValueError(f"{name} needs {sorted(ITEM_REQUIRED)} and optional quiz fields")
    item_id = _slug(row["id"], f"{name}.id")
    if item_id in seen:
        raise ValueError(f"duplicate item id {item_id!r}")
    seen.add(item_id)
    fmt = row["format"]
    if fmt not in FORMATS:
        raise ValueError(f"{name}.format must be one of {FORMATS}")
    item = {
        "id": item_id,
        "format": fmt,
        "prompt": _text(row["prompt"], f"{name}.prompt"),
        "explanation": _text(row["explanation"], f"{name}.explanation"),
    }
    choice_ids = []
    if fmt in ("choice", "multi"):
        if "choices" not in row:
            raise ValueError(f"{name} {fmt} needs choices")
        item["choices"], choice_ids = _choices(row["choices"], f"{name}.choices")
    elif "choices" in row:
        raise ValueError(f"{name} {fmt} does not take choices")
    item["answer"] = _answer(fmt, row["answer"], choice_ids, f"{name}.answer")
    if "hints" in row:
        item["hints"] = _string_list(row["hints"], f"{name}.hints")
    if "model" in row:
        item["model"] = _model_id(row["model"], f"{name}.model")
    if "case" in row:
        item["case"] = _slug(row["case"], f"{name}.case")
    if "conditions" in row:
        item["conditions"] = _params(row["conditions"], f"{name}.conditions")
    if "tags" in row:
        item["tags"] = _string_list(row["tags"], f"{name}.tags", unique=True)
    if "difficulty" in row:
        if row["difficulty"] not in DIFFICULTIES:
            raise ValueError(f"{name}.difficulty must be one of {DIFFICULTIES}")
        item["difficulty"] = row["difficulty"]
    if "circuit" in row:
        item["circuit"] = _circuit(row["circuit"], f"{name}.circuit")
    if "open" in row:
        item["open"] = _open(row["open"], item, f"{name}.open")
    elif item.get("case") or item.get("model") or item.get("circuit"):
        item["open"] = _open({key: item[key] for key in ("case", "model", "circuit") if key in item}
                             | ({"params": item["conditions"]} if item.get("conditions") else {}),
                             item, f"{name}.open")
    return item


def validate_quiz(pack):
    """Return a normalized quiz pack. Unknown keys and dangling model ids fail."""
    if not isinstance(pack, dict) or not PACK_REQUIRED <= pack.keys() <= PACK_REQUIRED | PACK_OPTIONAL:
        raise ValueError(f"quiz pack needs {sorted(PACK_REQUIRED)} and optional note")
    if pack["schema"] != SCHEMA:
        raise ValueError(f"schema must be {SCHEMA}")
    items = pack["items"]
    if not isinstance(items, list) or not items:
        raise ValueError("items must be a nonempty list")
    seen = set()
    out = {
        "schema": SCHEMA,
        "id": _slug(pack["id"], "id"),
        "category": _slug(pack["category"], "category"),
        "title": _text(pack["title"], "title"),
        "items": [_item(row, index, seen) for index, row in enumerate(items)],
    }
    if "note" in pack:
        out["note"] = _text(pack["note"], "note")
    return out


def _ffss_value(document):
    if isinstance(document, dict) and set(document) == {"ffss"}:
        return document["ffss"]
    return document


def parse_ffss_toon(text):
    """Read one ``ffss:`` TOON document and return ``(kind, value)``."""
    value = _ffss_value(_toon().parse_toon(text))
    kind = classify_ffss(value)
    if kind == "circuit":
        return kind, _circuit(value, "ffss")
    return kind, validate_quiz(value)


def load_quiz(path):
    """Read a quiz pack from a ``.toon`` file or a Markdown manuscript with one quiz fence."""
    source = Path(path)
    text = source.read_text(encoding="utf-8")
    if source.suffix == ".md":
        packs = quiz_from_markdown(text)
        if len(packs) != 1:
            raise ValueError(f"{source} holds one ffss-quiz/1 fence, not {len(packs)}")
        return packs[0]
    kind, value = parse_ffss_toon(text)
    if kind != "quiz":
        raise ValueError(f"{source} is an ffss circuit, not a quiz pack")
    return value


def dump_quiz_toon(pack):
    """Write a validated pack as an ``ffss:`` TOON document."""
    return _toon().dump_toon({"ffss": validate_quiz(pack)})


_FENCE = re.compile(r"^```toon\n(.*?)^```[ \t]*$", re.M | re.S)


def quiz_from_markdown(text):
    """Quiz packs from a manuscript's ``ffss:`` fences; circuit fences are left alone."""
    packs = []
    for body in _FENCE.findall(text):
        if not body.startswith("ffss:"):
            continue
        kind, value = parse_ffss_toon(body)
        if kind == "quiz":
            packs.append(value)
    return packs


def _query_value(value):
    """Encode one href parameter so a string and a list never share a spelling.

    Lists are JSON arrays. Scalar commas stay in the value and ``urlencode``
    writes them as ``%2C``, so ``"a,b"`` and ``["a","b"]`` differ.
    """
    if isinstance(value, list):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def simulation_open(item):
    """Parameters and ``#simulation?...`` href that reopen the referenced simulation."""
    if not isinstance(item, dict):
        raise ValueError("quiz item must be an object")
    target = dict(item.get("open") or {})
    if item.get("case") and "case" not in target:
        target["case"] = item["case"]
    if item.get("model") and "model" not in target:
        target["model"] = item["model"]
    if item.get("circuit") and "circuit" not in target:
        target["circuit"] = item["circuit"]
    params = dict(item.get("conditions") or {})
    params.update(target.get("params") or {})
    reserved = RESERVED_PARAM_KEYS & params.keys()
    if reserved:
        raise ValueError(f"params must not use reserved keys {sorted(reserved)}")
    if not ({"case", "model", "experiment", "circuit"} & target.keys()) and not params:
        raise ValueError(f"{item.get('id', 'item')} has no simulation to open")
    query = []
    if target.get("case"):
        query.append(("case", target["case"]))
    if target.get("model"):
        query.append(("model", target["model"]))
    if target.get("experiment"):
        query.append(("experiment", target["experiment"]))
    for key in sorted(params):
        query.append((key, _query_value(params[key])))
    href = "#simulation"
    if query:
        href += "?" + urlencode(query)
    opened = {"href": href, "params": params}
    for key in ("case", "model", "experiment"):
        if target.get(key):
            opened[key] = target[key]
    if target.get("circuit"):
        opened["circuit"] = target["circuit"]
    return opened


def quiz_ui_payload(pack):
    """JSON-ready quiz document for the generic quiz UI, with open links filled in."""
    quiz = validate_quiz(pack)
    items = []
    for item in quiz["items"]:
        row = dict(item)
        if item.get("open") or item.get("case") or item.get("model") or item.get("circuit") or item.get("conditions"):
            row["open"] = simulation_open(item)
        items.append(row)
    payload = {key: quiz[key] for key in ("schema", "id", "category", "title")}
    if "note" in quiz:
        payload["note"] = quiz["note"]
    payload["items"] = items
    json.dumps(payload, ensure_ascii=False, allow_nan=False)
    return payload


def dump_quiz_ui_toon(pack):
    """Portable, prevalidated UI payload; the ffss_quiz_ui envelope is not an editable quiz pack."""
    return _toon().dump_toon({"ffss_quiz_ui": quiz_ui_payload(pack)})


def _category_row(row, seen_ids, members):
    if (not isinstance(row, dict) or set(row) != CATEGORY_KEYS
            or not isinstance(row["label"], str) or not row["label"].strip()
            or not isinstance(row["members"], list) or not row["members"]):
        raise ValueError(f"invalid category: {row!r}")
    category_id = _slug(row["id"], "category.id")
    if category_id in seen_ids:
        raise ValueError(f"duplicate category id {category_id!r}")
    seen_ids.add(category_id)
    choices = []
    for key in row["members"]:
        member = _slug(key, "category.members[]")
        if member in members:
            raise ValueError(f"duplicate experiment in categories: {member!r}")
        members.add(member)
        choices.append(member)
    return {"id": category_id, "label": row["label"], "members": choices}


def attach_quiz_to_categories(categories, pack):
    """Append the pack id to its category ``members``, keeping the existing row shape.

    Existing experiment ids stay unique. The pack id uses the same slug grammar
    as workshop case ids, so ``categories`` can list it without a new field.
    """
    quiz = validate_quiz(pack)
    if not isinstance(categories, list) or not categories:
        raise ValueError("categories must partition the existing unique experiment IDs")
    seen_ids, members, rows = set(), set(), []
    for row in categories:
        rows.append(_category_row(row, seen_ids, members))
    if quiz["category"] not in seen_ids:
        raise ValueError(f"quiz category {quiz['category']!r} is not in categories")
    if quiz["id"] in members:
        raise ValueError(f"quiz pack id {quiz['id']!r} is already a category member")
    attached = []
    for row in rows:
        members_out = list(row["members"])
        if row["id"] == quiz["category"]:
            members_out.append(quiz["id"])
        attached.append({"id": row["id"], "label": row["label"], "members": members_out})
    return attached
