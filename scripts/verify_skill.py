#!/usr/bin/env python3
"""Static and cross-LLM hygiene verifier for persistent-project-execution."""

import argparse
import re
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SKILL_MD = SKILL_DIR / "SKILL.md"
MAX_NAME_LEN = 64
MAX_DESC_LEN = 250  # Safe across Claude Code listing truncation, Codex, Gemini, agentskills.io
MAX_BODY_WORDS = 500
MAX_BODY_LINES = 120
ALLOWED_FRONTMATTER_KEYS = {"name", "description"}
FORBIDDEN_FILES = {"README.md", "CHANGELOG.md", "INSTALLATION_GUIDE.md"}
FORBIDDEN_DIRS = {"tools", "validation"}
FORBIDDEN_PATTERNS = [
    r"envelope\.schema\.json",
    r"grant\.schema\.json",
    r"\.ppe-publications",
    r"tools/(?:publisher|admission|controller)\.py",
    r"\[TODO:",
]


def parse_frontmatter(text: str):
    match = re.match(r"^---\n(.*?)\n---\n?", text, re.DOTALL)
    if not match:
        return None, None
    fm_lines = match.group(1).splitlines()
    fm = {}
    for line in fm_lines:
        if not line.strip():
            continue
        if ":" not in line:
            return None, None
        key, val = line.split(":", 1)
        fm[key.strip()] = val.strip().strip('"').strip("'")
    body = text[match.end():]
    return fm, body


def run_checks(check_vendors: bool = False):
    results = []

    def check(name: str, ok: bool, detail: str):
        results.append((name, ok, detail))

    # 1. SKILL.md presence
    check("skill_md_exists", SKILL_MD.is_file(), str(SKILL_MD))
    if not SKILL_MD.is_file():
        return results

    raw = SKILL_MD.read_text(encoding="utf-8")
    fm, body = parse_frontmatter(raw)
    check("frontmatter_valid", fm is not None, "YAML frontmatter parsed")
    if fm is None:
        return results

    # 2. Cross-LLM minimal frontmatter keys
    keys = set(fm.keys())
    check(
        "frontmatter_keys_portable",
        keys == ALLOWED_FRONTMATTER_KEYS,
        f"keys={sorted(keys)} expected={sorted(ALLOWED_FRONTMATTER_KEYS)}",
    )

    # 3. Name matches folder and kebab-case
    name = fm.get("name", "")
    name_ok = (
        bool(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name))
        and len(name) <= MAX_NAME_LEN
        and name == SKILL_DIR.name
    )
    check("name_valid_and_matches_dir", name_ok, f"name={name!r}, dir={SKILL_DIR.name!r}")

    # 4. Description length, no angle brackets, trigger + negative boundary
    desc = fm.get("description", "")
    check("description_length_le_250", 0 < len(desc) <= MAX_DESC_LEN, f"{len(desc)}/{MAX_DESC_LEN} chars")
    check("description_no_angle_brackets", "<" not in desc and ">" not in desc, "no < or >")
    check(
        "description_trigger_and_boundary",
        desc.startswith("Use when ") and "Not for " in desc,
        "starts with 'Use when ' and includes 'Not for ' boundary",
    )

    # 5. Body conciseness (words + lines)
    body_words = len(body.split())
    body_lines = len(body.strip().splitlines())
    check("body_words_budget", body_words <= MAX_BODY_WORDS, f"{body_words}/{MAX_BODY_WORDS} words")
    check("body_lines_budget", body_lines <= MAX_BODY_LINES, f"{body_lines}/{MAX_BODY_LINES} lines")

    # 6. Gotchas section present
    check("has_gotchas_section", bool(re.search(r"^##\s+Gotchas\b", body, re.MULTILINE)), "## Gotchas present")

    # 7. Links resolve, strictly 1 level deep, and no orphan references
    links = re.findall(r"\[[^\]]+\]\(([^)]+)\)", body)
    rel_links = [lnk for lnk in links if not lnk.startswith(("http://", "https://", "#"))]
    all_resolve = True
    one_level = True
    referenced_files = set()
    for lnk in rel_links:
        target = (SKILL_DIR / lnk).resolve()
        if not target.is_file():
            all_resolve = False
        parts = Path(lnk).parts
        if len(parts) != 2 or parts[0] != "references":
            one_level = False
        referenced_files.add(target)
    check("relative_links_resolve", all_resolve and len(rel_links) >= 1, f"links={rel_links}")
    check("references_one_level_deep", one_level, f"links={rel_links}")

    ref_dir = SKILL_DIR / "references"
    actual_refs = {p.resolve() for p in ref_dir.glob("*") if p.is_file()} if ref_dir.is_dir() else set()
    orphans = sorted(p.name for p in actual_refs - referenced_files)
    check("no_orphan_references", len(orphans) == 0, f"orphans={orphans}")

    # 8. Long references (>100 lines) include a Contents section
    toc_ok = True
    toc_issues = []
    for ref in sorted(actual_refs):
        lines = ref.read_text(encoding="utf-8").splitlines()
        if len(lines) > 100 and not any(re.match(r"^##\s+(?:Table of )?Contents\b", l) for l in lines[:15]):
            toc_ok = False
            toc_issues.append(f"{ref.name} ({len(lines)} lines)")
    check("long_references_have_toc", toc_ok, f"issues={toc_issues}")

    # 9. No forbidden extraneous files/dirs or legacy broker references
    found_forbidden_files = sorted(f for f in FORBIDDEN_FILES if (SKILL_DIR / f).exists())
    found_forbidden_dirs = sorted(d for d in FORBIDDEN_DIRS if (SKILL_DIR / d).exists())
    check(
        "no_extraneous_package_bloat",
        not found_forbidden_files and not found_forbidden_dirs,
        f"files={found_forbidden_files} dirs={found_forbidden_dirs}",
    )

    all_md = [SKILL_MD, *sorted(actual_refs)]
    pattern_hits = []
    for md in all_md:
        txt = md.read_text(encoding="utf-8")
        for pat in FORBIDDEN_PATTERNS:
            if re.search(pat, txt):
                pattern_hits.append(f"{md.name}:{pat}")
    check("no_legacy_broker_or_todos", len(pattern_hits) == 0, f"hits={pattern_hits}")

    # 10. Optional local vendor quick_validate.py checks
    if check_vendors:
        vendor_scripts = [
            ("codex_quick_validate", Path.home() / ".codex/skills/.system/skill-creator/scripts/quick_validate.py"),
            (
                "claude_quick_validate",
                Path.home()
                / ".claude/skills/synced/dde8a1a8-29cd-4331-9fa8-c56c1cdb6ec8_fc0d82f0-052f-4e78-a0d1-768b0ed00695/skill-creator/scripts/quick_validate.py",
            ),
        ]
        for label, script in vendor_scripts:
            if script.is_file():
                proc = subprocess.run([sys.executable, str(script), str(SKILL_DIR)], capture_output=True, text=True)
                msg = (proc.stdout + proc.stderr).strip()
                check(label, proc.returncode == 0, msg)

    return results


def main():
    parser = argparse.ArgumentParser(description="Verify persistent-project-execution skill hygiene.")
    parser.add_argument("--check-vendors", action="store_true", help="Also run local Claude/Codex quick_validate.py if installed.")
    args = parser.parse_args()

    results = run_checks(check_vendors=args.check_vendors)
    passed = sum(1 for _, ok, _ in results if ok)
    for name, ok, detail in results:
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {name}: {detail}")
    print(f"\nSummary: {passed}/{len(results)} checks passed.")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
