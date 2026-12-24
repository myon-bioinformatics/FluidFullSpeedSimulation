"""Checks for generated spatial JSON against checked-in physical coordinates."""

import math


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
