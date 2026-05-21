#!/usr/bin/env python3
"""
Test runner for the pine-ini C89 library.

Compiles pine-test.c, runs validate / get actions against a series of
test cases, and writes an HTML test report to pine-test-report.html.

Compatible with Python 3.4.
"""

import subprocess
import sys
import os
import datetime
import platform

try:
    from html import escape as html_escape
except ImportError:
    from cgi import escape as html_escape


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
EXE_NAME   = "pine-test.exe" if platform.system() == "Windows" else "pine-test"
EXE_PATH   = os.path.join(SCRIPT_DIR, EXE_NAME)
REPORT_PATH = os.path.join(SCRIPT_DIR, "pine-test-report.html")

CC = os.environ.get("CC", "gcc")


# ==============================================================================
#  Compilation
# ==============================================================================

def compile_test_program():
    """Compile pine-ini.c and pine-test.c into the test executable."""
    sources = [
        os.path.join(SCRIPT_DIR, "pine-ini.c"),
        os.path.join(SCRIPT_DIR, "pine-test.c"),
    ]
    cmd = [CC, "-std=c89", "-Wall", "-o", EXE_PATH] + sources
    print("[COMPILE] " + " ".join(cmd))
    try:
        subprocess.check_call(cmd)
        print("[COMPILE] Success: {0}\n".format(EXE_PATH))
        return True
    except subprocess.CalledProcessError as e:
        print("[COMPILE] Failed (exit {0})".format(e.returncode))
        return False
    except OSError as e:
        print("[COMPILE] Cannot run '{0}': {1}".format(CC, e))
        return False


# ==============================================================================
#  Helpers
# ==============================================================================

def run_pine_test(ini_text, *args):
    """
    Run pine-test with the given INI text and arguments.

    Returns (stdout, stderr, exit_code).
    """
    cmd = [EXE_PATH, ini_text] + list(args)
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    out, err = proc.communicate()
    return (
        out.decode("utf-8", errors="replace").strip(),
        err.decode("utf-8", errors="replace").strip(),
        proc.returncode,
    )


def run_validate(ini_text):
    """Run validate action, return (stdout, exit_code)."""
    out, err, rc = run_pine_test(ini_text, "-a", "validate")
    return out, rc


def run_get(ini_text, section, key, default):
    """Run get action, return (stdout, exit_code)."""
    out, err, rc = run_pine_test(
        ini_text,
        "-a", "get",
        "-s", section,
        "-k", key,
        "-d", default,
    )
    return out, rc


# ==============================================================================
#  Test data
# ==============================================================================

INI_VALID = (
    "hello=1\n"
    "; General setting\n"
    "[General]\n"
    "sLanguage=ENGLISH\n"
    "uGridsToLoad=7\n"
    "uExterior Cell Buffer=64\n"
    "iPreloadSizeLimit=262144000\n"
    "\n"
    "[Display]\n"
    "fShadowLODMaxStartFade=1000.0\n"
    "fSpecularLODMaxStartFade=2000.0\n"
    "fLightLODMaxStartFade=3500.0\n"
    "iShadowMapResolutionPrimary=4096\n"
    "bAllowScreenshot=1\n"
    "fDefaultWorldFOV=80\n"
    "fDefault1stPersonFOV=80.0000\n"
    "\n"
    "[Audio]\n"
    "fMusicDuckingSeconds=6.0\n"
    "fMusicUnDuckingSeconds=8.0\n"
    "fMenuModeFadeOutTime=3.0\n"
    "fMenuModeFadeInTime=1.0\n"
    "\n"
    "; Override previous general setting\n"
    "[General]\n"
    "   sLanguage = \"CHINESE\""
)

INI_DEFAULT_SECTION = (
    "key1=value1\n"
    "key2=value2\n"
    "key3=100\n"
)

INI_COMMENTS = (
    "; This is a comment\n"
    "; Another comment\n"
    ";; Not a section, still a comment\n"
)

INI_QUOTED = (
    "[Paths]\n"
    "root=     \"C:\\Program Files\\App\"     \n"
    "alt= 'some value'  \n"
)

INI_ILLEGAL = (
    "hello=1\n"
    "; comment\n"
    "- [Broken]\n"
)

INI_EMPTY_KEY = (
    "hello=1\n"
    "=no_key\n"
)

INI_SECTION_EXCEED = (
    "[S01]\na=1\n[S02]\na=1\n[S03]\na=1\n[S04]\na=1\n[S05]\na=1\n"
    "[S06]\na=1\n[S07]\na=1\n[S08]\na=1\n[S09]\na=1\n[S10]\na=1\n"
    "[S11]\na=1\n[S12]\na=1\n[S13]\na=1\n[S14]\na=1\n[S15]\na=1\n"
    "[S16]\na=1\n[S17]\na=1\n[S18]\na=1\n[S19]\na=1\n[S20]\na=1\n"
    "[S21]\na=1\n[S22]\na=1\n[S23]\na=1\n[S24]\na=1\n"
    "[S25]\na=1\n[S26]\na=1\n"
)

INI_PARAM_EXCEED = (
    "b0=0\n"
    "[vars]\n"
    "v01=01\nv02=02\nv03=03\nv04=04\nv05=05\nv06=06\n"
    "v07=07\nv08=08\nv09=09\nv10=10\nv11=11\nv12=12\n"
    "v13=13\nv14=14\nv15=15\nv16=16\nv17=17\nv18=18\n"
    "v19=19\nv20=20\nv21=21\nv22=22\nv23=23\nv24=24\n"
    "v25=25\nv26=26\n"
)

# ---------------------------------------------------------------------------
#  Validate test cases  (name, ini_text, expected_code)
# ---------------------------------------------------------------------------
VALIDATE_TESTS = [
    (
        "validate: valid INI with sections/comments/override",
        INI_VALID,
        0,
    ),
    (
        "validate: default section only",
        INI_DEFAULT_SECTION,
        0,
    ),
    (
        "validate: comment-only file",
        INI_COMMENTS,
        0,
    ),
    (
        "validate: quoted values",
        INI_QUOTED,
        0,
    ),
    (
        "validate: empty input",
        "",
        0,
    ),
    (
        "validate: illegal pattern",
        INI_ILLEGAL,
        1,   # PINE_INI_ERRCODE_ILLEGAL_PATTERN
    ),
    (
        "validate: empty key",
        INI_EMPTY_KEY,
        2,   # PINE_INI_ERRCODE_EMPTY_KEY
    ),
    (
        "validate: section exceed",
        INI_SECTION_EXCEED,
        3,   # PINE_INI_ERRCODE_SECTION_EXCEED
    ),
    (
        "validate: param exceed",
        INI_PARAM_EXCEED,
        4,   # PINE_INI_ERRCODE_PARAMS_EXCEED
    ),
]

# ---------------------------------------------------------------------------
#  Get test cases  (name, ini_text, section, key, default, expected)
# ---------------------------------------------------------------------------
GET_TESTS = [
    (
        "get: existing key in section",
        INI_VALID,
        "Display",
        "bAllowScreenshot",
        "0",
        "1",
    ),
    (
        "get: non-existing key in existing section",
        INI_VALID,
        "Display",
        "bNotExist",
        "FALLBACK",
        "FALLBACK",
    ),
    (
        "get: non-existing section",
        INI_VALID,
        "NoSuchSection",
        "key",
        "DEFAULT",
        "DEFAULT",
    ),
    (
        "get: from _default (key before any section)",
        INI_VALID,
        "_default",
        "hello",
        "",
        "1",
    ),
    (
        "get: quoted value is unquoted on retrieval",
        INI_QUOTED,
        "Paths",
        "root",
        "",
        "C:\\Program Files\\App",
    ),
    (
        "get: single-quoted value is unquoted",
        INI_QUOTED,
        "Paths",
        "alt",
        "",
        "some value",
    ),
    (
        "get: override value (second section wins)",
        INI_VALID,
        "General",
        "sLanguage",
        "",
        "CHINESE",
    ),
    (
        "get: key from default section only",
        INI_DEFAULT_SECTION,
        "_default",
        "key3",
        "0",
        "100",
    ),
    (
        "get: missing key in default section returns default",
        INI_DEFAULT_SECTION,
        "_default",
        "no_key",
        "hello",
        "hello",
    ),
]


# ==============================================================================
#  Runner
# ==============================================================================

def run_all_tests():
    """Run all test cases, return list of result dicts."""
    results = []
    test_no = 0

    # ---- validate tests ----
    for name, ini_text, expected in VALIDATE_TESTS:
        test_no += 1
        out, rc = run_validate(ini_text)
        actual = out
        expected_str = str(expected)
        passed = (rc == 0 and actual == expected_str)
        results.append({
            "no":       test_no,
            "name":     name,
            "action":   "validate",
            "expected": expected_str,
            "actual":   actual,
            "passed":   passed,
        })

    # ---- get tests ----
    for name, ini_text, section, key, default, expected in GET_TESTS:
        test_no += 1
        out, rc = run_get(ini_text, section, key, default)
        actual = out
        passed = (rc == 0 and actual == expected)
        results.append({
            "no":       test_no,
            "name":     name,
            "action":   "get",
            "expected": expected,
            "actual":   actual,
            "passed":   passed,
        })

    return results


# ==============================================================================
#  HTML report
# ==============================================================================

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Pine INI Test Report</title>
<style>
    body {{
        font-family: Consolas, "Courier New", monospace;
        background: #1e1e1e;
        color: #d4d4d4;
        margin: 0;
        padding: 20px;
    }}
    h1 {{
        color: #569cd6;
        border-bottom: 1px solid #3c3c3c;
        padding-bottom: 10px;
    }}
    .meta {{
        color: #808080;
        font-size: 0.9em;
        margin-bottom: 20px;
    }}
    .summary {{
        margin-bottom: 20px;
        padding: 12px 16px;
        border-radius: 4px;
        background: #252526;
    }}
    .summary .total {{ color: #dcdcaa; }}
    .summary .passed {{ color: #4ec9b0; }}
    .summary .failed {{ color: #f44747; }}
    table {{
        width: 100%;
        border-collapse: collapse;
    }}
    th {{
        text-align: left;
        background: #333333;
        color: #569cd6;
        padding: 8px 10px;
        font-weight: normal;
    }}
    td {{
        padding: 6px 10px;
        border-bottom: 1px solid #2d2d2d;
        vertical-align: top;
    }}
    tr:hover td {{
        background: #2a2d2e;
    }}
    .col-no {{ width: 50px; color: #808080; }}
    .col-name {{ min-width: 300px; }}
    .col-action {{ width: 80px; color: #ce9178; }}
    .col-expected {{ min-width: 200px; word-break: break-all; }}
    .col-actual {{ min-width: 200px; word-break: break-all; }}
    .col-status {{ width: 70px; font-weight: bold; }}
    .pass {{ color: #4ec9b0; }}
    .fail {{ color: #f44747; }}
    .note {{
        color: #808080;
        font-size: 0.85em;
        margin-top: 20px;
    }}
</style>
</head>
<body>

<h1>Pine INI Test Report</h1>

<div class="meta">
    Generated: {timestamp}<br>
    Host: {hostname} / {platform}<br>
    Compiler: {compiler}
</div>

<div class="summary">
    Total: <span class="total">{total}</span>
    &nbsp;|&nbsp;
    Passed: <span class="passed">{passed}</span>
    &nbsp;|&nbsp;
    Failed: <span class="failed">{failed}</span>
    &nbsp;|&nbsp;
    Pass rate: <span class="{rate_class}">{rate:.1f}%</span>
</div>

<table>
<thead>
<tr>
    <th class="col-no">#</th>
    <th class="col-name">Test</th>
    <th class="col-action">Action</th>
    <th class="col-expected">Expected</th>
    <th class="col-actual">Actual</th>
    <th class="col-status">Status</th>
</tr>
</thead>
<tbody>
{table_rows}
</tbody>
</table>

<p class="note">Generated by pine-test.py &mdash; Pine INI C89 test suite</p>

</body>
</html>
"""

ROW_TEMPLATE = (
    '<tr>'
    '<td class="col-no">{no}</td>'
    '<td class="col-name">{name}</td>'
    '<td class="col-action">{action}</td>'
    '<td class="col-expected"><code>{expected}</code></td>'
    '<td class="col-actual"><code>{actual}</code></td>'
    '<td class="col-status {css_class}">{label}</td>'
    '</tr>'
)


def generate_report(results):
    """Generate HTML test report and write to REPORT_PATH."""
    total  = len(results)
    passed = sum(1 for r in results if r["passed"])
    failed = total - passed
    rate   = (passed / total * 100.0) if total > 0 else 0.0

    rows = []
    for r in results:
        css_class = "pass" if r["passed"] else "fail"
        label     = "PASS" if r["passed"] else "FAIL"
        rows.append(ROW_TEMPLATE.format(
            no       = r["no"],
            name     = html_escape(r["name"]),
            action   = html_escape(r["action"]),
            expected = html_escape(r["expected"]),
            actual   = html_escape(r["actual"]),
            css_class = css_class,
            label    = label,
        ))

    rate_class = "pass" if rate >= 90.0 else ("fail" if rate < 50.0 else "")

    html = HTML_TEMPLATE.format(
        timestamp   = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        hostname    = platform.node(),
        platform    = platform.platform(),
        compiler    = os.environ.get("CC", "gcc"),
        total       = total,
        passed      = passed,
        failed      = failed,
        rate        = rate,
        rate_class  = rate_class,
        table_rows  = "\n".join(rows),
    )

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(html)

    return REPORT_PATH


# ==============================================================================
#  Entry point
# ==============================================================================

def main():
    """Main entry point."""
    print("=" * 60)
    print(" Pine INI Test Suite")
    print("=" * 60)
    print()

    if not compile_test_program():
        print("[FATAL] Compilation failed -- aborting.")
        sys.exit(1)

    print("Running {0} validate + {1} get tests...\n".format(
        len(VALIDATE_TESTS), len(GET_TESTS)))

    results = run_all_tests()

    passed = sum(1 for r in results if r["passed"])
    failed = len(results) - passed

    for r in results:
        status = "PASS" if r["passed"] else "FAIL"
        print("  [{0}] #{1:02d} {2}".format(status, r["no"], r["name"]))

    print()
    print("Results: {0} total, {1} passed, {2} failed".format(
        len(results), passed, failed))

    report = generate_report(results)
    print("\nHTML report written to: {0}".format(report))

    if failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
