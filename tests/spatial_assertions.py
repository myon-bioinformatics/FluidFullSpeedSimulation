"""Checks for generated spatial JSON and rich exports against checked-in documents."""

import math
from importlib.machinery import PathFinder
from pathlib import Path


def portfolio_toon(test, *, allow_pinned=False):
    """The publication checkout's TOON codec (PYTHONPATH=../myon-bioinformatics.github.io/vendor), or skip.

    Ask sys.path itself: reading fluidlib/guide_tables.toon registers Ironmate's pinned
    copy as sys.modules["toon_format"], so a bare import no longer says the checkout is there.
    """
    if PathFinder.find_spec("toon_format") is None:
        if not allow_pinned:
            test.skipTest("Portfolio TOON required for export verification")
        # The tracked rich-export duplicate is now replaced by its digest. Run
        # that check even in ordinary CI, using the source-checked parser that
        # already reads the canonical guide tables. No external dependency.
        from fluidlib import guide_tables
        guide_tables()
        import toon_format
        expected = Path(__file__).resolve().parents[1] / "vendor/toon_format/__init__.py"
        test.assertEqual(Path(toon_format.__file__).resolve(), expected.resolve())
        return toon_format
    import toon_format

    return toon_format


def assert_spatial_record(test, saved, generated):
    """Compare coordinate samples within the existing 1e-12 acceptance bound.

    Math library last bits vary by OS. All metadata, element order, counts
    and coordinate types remain exact; only finite point coordinates may vary.
    """
    test.assertEqual({k: v for k, v in saved.items() if k != "args"},
                     {k: v for k, v in generated.items() if k != "args"})
    test.assertEqual(
        {k: v for k, v in saved["args"].items() if k != "elements"},
        {k: v for k, v in generated["args"].items() if k != "elements"},
    )
    left, right = saved["args"]["elements"], generated["args"]["elements"]
    test.assertEqual(len(left), len(right))
    for i, (a, b) in enumerate(zip(left, right, strict=True)):
        test.assertEqual({k: v for k, v in a.items() if k != "points"},
                         {k: v for k, v in b.items() if k != "points"})
        test.assertEqual(len(a["points"]), len(b["points"]))
        for j, (p, q) in enumerate(zip(a["points"], b["points"], strict=True)):
            test.assertEqual(len(p), len(q))
            for k, (x, y) in enumerate(zip(p, q, strict=True)):
                test.assertIs(type(x), type(y))
                test.assertIn(type(x), (int, float))
                test.assertTrue(math.isfinite(x) and math.isfinite(y))
                test.assertLessEqual(abs(x - y), 1e-12, (i, j, k, x, y))
