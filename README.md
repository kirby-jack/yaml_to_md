## YAML -> Markdown (f-string style templates)

This helper turns one or more YAML files into a Markdown string using an **f-string style** template.

You write `output_structure` using `{key}` placeholders (like `{title}`, `{definition}`, `{includes}`, `{excludes}`, etc.). The function loads each YAML file as a `dict`, then substitutes placeholders with YAML values. **`yaml_files`** can be a list of paths or a single directory path—for a directory, all `*.yaml` files in it are loaded in sorted order.

- **Scalars** (strings/numbers/bools) become plain text.
- **Lists** become Markdown bullet lines.
- With `include_key_names=True`, the renderer uses `key:` headers (and list values become `key:\n- ...`).
- With `strict=True` (default), it raises a `KeyError` if any `{key}` placeholder is missing in **any** YAML file (fail fast).

### Why this is simple

Instead of writing a bespoke helper for each output format (or manually building nested Markdown lists), you just provide a template:

```python
output_structure = "{title}\n{definition}\n{includes}\n{excludes}"
```

That’s it.

**Run the unit tests:** `python3 -m unittest tests.test_readme_examples -v`

---

## Example 1 (inline `label: value`)

Template:

```python
output_structure = "{label_id}: {definition}\n"
include_key_names = False
```

Code:

```python
from yaml_to_md import create_string_from_yaml_files

md = create_string_from_yaml_files(
    yaml_files=[
        "yaml_to_md/tests/generic_taxonomy_1.yaml",
        "yaml_to_md/tests/generic_taxonomy_2.yaml",
    ],
    output_structure="- {label_id}: {definition}",
    include_key_names=False,
    separator="\n"
)
print(md)
```

Where:  
`generic_taxonomy_1.yaml`

```yaml
label_id: macro_economy
title: Macro Economy & Financial Conditions
version: "1.0"
status: active
definition: >
  Use this taxonomy for events about economy-wide macroeconomic conditions, macro data releases, and monetary/financial conditions
  (rates, inflation, growth, jobs, credit, FX).
includes:
  - central bank decisions and communication affecting rates/yields (Fed, ECB, BoE, PBOC, etc.)
  - inflation prints and inflation expectations (CPI/PCE) affecting consumer spending or discount rates
  - etc...
excludes:
  - broad government policy/legislation/regulation, trade restrictions, sanctions/export controls, or geopolitical conflicts (use policy_legislation_geopolitics)
  - etc...
boundary_rules:
  - If the event is a macro data release or central-bank decision (rates/inflation/growth/jobs/credit/FX), use this label.
  - If the event is a law/regulation/bill, trade restriction, sanctions/export controls, or a geopolitical event, use policy_legislation_geopolitics (not this label).
  - etc...
```

Where:  
`generic_taxonomy_2.yaml`

```yaml
label_id: legal_regulatory
title: Legal & Regulatory Enforcement (Non-M&A)
version: "1.0"
status: active
definition: >
  Use this taxonomy for events about specific legal, judicial, or regulatory enforcement actions and proceedings (excluding M&A control transactions). 
includes:
  - lawsuits filed against/by the subject (antitrust/competition, IP/patent, consumer, contract, employment, securities, etc.)
  - formal regulatory investigations or probes naming the subject (EU Commission, DOJ/FTC, CMA, state AGs, etc.)
  - etc...
excludes:
  - mergers/acquisitions deal regulation or approvals/blocks tied to a control transaction (use mergers_acquisitions; this can be secondary if needed)
  - broad laws/regulations/bills/mandates of general applicability, even if the subject is mentioned as impacted (use policy_legislation_geopolitics)
  - etc...
boundary_rules:
  - If the main event is an subject-specific legal/regulatory step (lawsuit, probe, subpoena, fine, injunction, ruling, compliance order), use this label as primary.
  - If the main event is a sector-wide bill/law/regulation being proposed/passed/implemented and the subject is only an impacted firm/commentator, use policy_legislation_geopolitics.
  - etc...
```

Example output:

```text
- macro_economy: Use this taxonomy for events about economy-wide macroeconomic conditions, macro data releases, and monetary/financial conditions (rates, inflation, growth, jobs, credit, FX).
- legal_regulatory: Use this taxonomy for events about specific legal, judicial, or regulatory enforcement actions and proceedings (excluding M&A control transactions).
```

**Note**: if `separator: str = "\n\n---\n\n",` (default value), then output is:

```text
macro_economy: Use this taxonomy for events about economy-wide macroeconomic conditions, macro data releases, and monetary/financial conditions (rates, inflation, growth, jobs, credit, FX).

---

legal_regulatory: Use this taxonomy for events about specific legal, judicial, or regulatory enforcement actions and proceedings (excluding M&A control transactions). 
```

---

## Example 2 (header blocks + nested bullet lists)

Template:

```python
output_structure = "{title}\n{definition}\n{includes}\n{excludes}\n"
include_key_names = True
```

Code:

```python
from yaml_to_md import create_string_from_yaml_files

md = create_string_from_yaml_files(
    yaml_files=[
        "yaml_to_md/tests/generic_taxonomy_1.yaml",
        "yaml_to_md/tests/generic_taxonomy_2.yaml",
    ],
    output_structure="{title}\n\n{definition}\n\n{includes}\n\n{excludes}\n",
    include_key_names=True,
)
print(md)
```

Example output (using the generic taxonomy YAML above):

```text
title: Macro Economy & Financial Conditions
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
- etc...
```

---

## Notes

1. **Template placeholders are `{key}` tokens** (not Python variables). You can use whitespace/newlines freely; indentation on the placeholder line is used to align rendered list bullets.
2. **Lists are rendered as Markdown bullets** automatically when the YAML value is a list.
3. **Missing keys fail fast** by default (`strict=True`).

---

## Why I made this

I maintain YAML-driven, conditional taxonomies for hierarchical information systems and use them as structured context when prompting large language models. This utility gives me a single, consistent way to turn any of those YAMLs into prompt-ready Markdown—so I can generate uniform instructions and taxonomy snippets across projects without custom glue code per file or format.

---

[![LinkedIn](https://img.shields.io/badge/linkedin-%230077B5.svg?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/kirby-jack/)