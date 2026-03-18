"""
Tests that the README examples produce the exact output documented in README.md.
Uses fixtures in tests/ (generic_taxonomy_1.yaml, generic_taxonomy_2.yaml).
"""
from pathlib import Path
import sys
import unittest

# Ensure package is importable when running tests from repo root or tests/
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

try:
    from yaml_to_md import create_string_from_yaml_files
except ModuleNotFoundError:
    from main import create_string_from_yaml_files

TESTS_DIR = Path(__file__).resolve().parent


# --- Example 1 expected output (exact from README) ---
EXPECTED_EXAMPLE_1 = """macro_economy: Use this taxonomy for events about economy-wide macroeconomic conditions, macro data releases, and monetary/financial conditions (rates, inflation, growth, jobs, credit, FX).

---

legal_regulatory: Use this taxonomy for events about specific legal, judicial, or regulatory enforcement actions and proceedings (excluding M&A control transactions)."""


# --- Example 2 expected output (exact from README) ---
EXPECTED_EXAMPLE_2 = """title: Macro Economy & Financial Conditions
definition:
    Use this taxonomy for events about economy-wide macroeconomic conditions, macro data releases, and monetary/financial conditions (rates, inflation, growth, jobs, credit, FX).
includes:
- central bank decisions and communication affecting rates/yields (Fed, ECB, BoE, PBOC, etc.)
- inflation prints and inflation expectations (CPI/PCE) affecting consumer spending or discount rates
- etc...
excludes:
- broad government policy/legislation/regulation, trade restrictions, sanctions/export controls, or geopolitical conflicts (use policy_legislation_geopolitics)
- etc...

---

title: Legal & Regulatory Enforcement (Non-M&A)
definition:
    Use this taxonomy for events about specific legal, judicial, or regulatory enforcement actions and proceedings (excluding M&A control transactions).
includes:
- lawsuits filed against/by the subject (antitrust/competition, IP/patent, consumer, contract, employment, securities, etc.)
- formal regulatory investigations or probes naming the subject (EU Commission, DOJ/FTC, CMA, state AGs, etc.)
- etc...
excludes:
- mergers/acquisitions deal regulation or approvals/blocks tied to a control transaction (use mergers_acquisitions; this can be secondary if needed)
- broad laws/regulations/bills/mandates of general applicability, even if the subject is mentioned as impacted (use policy_legislation_geopolitics)
- etc..."""


class TestReadmeExamples(unittest.TestCase):
    """Assert README code examples produce the exact output documented in README.md."""

    def test_readme_example_1_output_matches_exactly(self):
        """README Example 1 (inline label: value) produces the exact documented output."""
        yaml_files = [
            str(TESTS_DIR / "generic_taxonomy_1.yaml"),
            str(TESTS_DIR / "generic_taxonomy_2.yaml"),
        ]
        md = create_string_from_yaml_files(
            yaml_files=yaml_files,
            output_structure="{label_id}: {definition}",
            include_key_names=False,
        )
        self.assertEqual(md, EXPECTED_EXAMPLE_1)

    def test_readme_example_2_output_matches_exactly(self):
        """README Example 2 (header blocks + nested bullet lists) produces the exact documented output."""
        yaml_files = [
            str(TESTS_DIR / "generic_taxonomy_1.yaml"),
            str(TESTS_DIR / "generic_taxonomy_2.yaml"),
        ]
        md = create_string_from_yaml_files(
            yaml_files=yaml_files,
            output_structure="{title}\n{definition}\n{includes}\n{excludes}\n",
            include_key_names=True,
        )
        self.assertEqual(md, EXPECTED_EXAMPLE_2)

    def test_yaml_files_accepts_directory_path(self):
        """Passing a directory to yaml_files loads all *.yaml files in sorted order and produces the same output as a list of paths."""
        md = create_string_from_yaml_files(
            yaml_files=str(TESTS_DIR),
            output_structure="{label_id}: {definition}",
            include_key_names=False,
        )
        self.assertEqual(md, EXPECTED_EXAMPLE_1)


if __name__ == "__main__":
    unittest.main()
