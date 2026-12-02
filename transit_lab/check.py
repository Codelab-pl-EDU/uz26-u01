#!/usr/bin/env python3
"""Self-check for the project "Transit Lab" (u01).

Run it in the project directory:

    python3 check.py

The script reads only the files your program produced. It never runs
your program, so generate the files first, then check them. Each
[fail] line names one requirement; fix it and run the script again.
"""
# Shared helpers for the project checkers.
#
# This file is not a checker on its own: `make.py` concatenates it with one
# module from `projects/` and writes a self-contained `check.py` for a student.
# Keep the helpers free of project knowledge; anything specific belongs in
# `projects/<name>.py`.

import csv
import os
import re
import sys


class Fail(Exception):
    pass


CHECKS = []
WARNINGS = []


def check(name):
    def register(function):
        CHECKS.append((name, function))
        return function
    return register


def warn(message):
    WARNINGS.append(message)


def read_text(path):
    if not os.path.exists(path):
        raise Fail("%s is missing" % path)
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def read_csv(path):
    if not os.path.exists(path):
        raise Fail("%s is missing" % path)
    with open(path, newline="", encoding="utf-8") as handle:
        rows = list(csv.reader(handle))
    if not rows:
        raise Fail("%s is empty" % path)
    return rows


def require_files(*names):
    missing = [name for name in names if not os.path.exists(name)]
    if missing:
        raise Fail("missing: %s" % ", ".join(missing))


def require_notes(*headings):
    text = read_text("notes.md")
    missing = [heading for heading in headings if heading not in text]
    if missing:
        raise Fail("notes.md has no section: %s" % " | ".join(missing))


def read_pnm(path):
    text = read_text(path)
    lines = [line.split("#")[0] for line in text.splitlines()]
    tokens = " ".join(lines).split()
    if not tokens:
        raise Fail("%s is empty" % path)
    magic = tokens[0]
    if magic not in ("P1", "P2", "P3"):
        raise Fail("%s starts with %r; use the text formats P1, P2 or P3" % (path, magic))
    try:
        width = int(tokens[1])
        height = int(tokens[2])
    except (IndexError, ValueError):
        raise Fail("%s: the width and the height are missing from the header" % path)
    index = 3
    maxval = 1
    if magic in ("P2", "P3"):
        try:
            maxval = int(tokens[3])
        except (IndexError, ValueError):
            raise Fail("%s: the maximum value is missing from the header" % path)
        index = 4
    channels = 3 if magic == "P3" else 1
    needed = width * height * channels
    values = tokens[index:]
    if len(values) != needed:
        raise Fail("%s: the header says %dx%d, which needs %d values, but the file has %d"
                   % (path, width, height, needed, len(values)))
    try:
        numbers = [int(value) for value in values]
    except ValueError:
        raise Fail("%s contains a value that is not an integer" % path)
    for number in numbers:
        if number < 0 or number > maxval:
            raise Fail("%s has the value %d, outside 0..%d" % (path, number, maxval))
    return {"magic": magic, "width": width, "height": height,
            "maxval": maxval, "values": numbers, "path": path}


def numbers_in(text):
    return [float(value) for value in re.findall(r"-?\d+(?:\.\d+)?", text)]


def functions_in(path, minimum=3):
    text = read_text(path)
    count = 0
    for line in text.splitlines():
        if re.match(r"^\s*def\s+\w+\s*\(", line):
            count += 1
    if count < minimum:
        raise Fail("%s defines %d functions; the brief asks for at least %d"
                   % (path, count, minimum))


def scan_sources(forbidden):
    for name in sorted(os.listdir(".")):
        if not name.endswith(".py") or name == "check.py":
            continue
        with open(name, encoding="utf-8") as handle:
            for number, line in enumerate(handle, start=1):
                code = line.split("#")[0]
                for token in forbidden:
                    if token in code:
                        warn("%s:%d uses %s; the brief asks for a different tool."
                             % (name, number, token))


def main():
    print("")
    print("Checking the project in %s" % os.getcwd())
    print("")
    passed = 0
    failed = 0
    for name, function in CHECKS:
        try:
            function()
        except Fail as error:
            failed += 1
            print("[fail] %s" % name)
            print("       %s" % error)
        except Exception as error:
            failed += 1
            print("[fail] %s" % name)
            print("       the check itself stopped: %s: %s" % (type(error).__name__, error))
        else:
            passed += 1
            print("[ok]   %s" % name)
    print("")
    for message in WARNINGS:
        print("[warn] %s" % message)
    if WARNINGS:
        print("")
    print("%d passed, %d failed" % (passed, failed))
    if failed:
        print("NOT READY YET - fix the [fail] lines above and run the script again.")
        return 1
    print("PROJECT READY - every automatic check passed. Show the program and notes.md.")
    return 0


# ------------------------------------------------------------- project
@check("the files named in the brief exist")
def files():
    require_files("grid_lab.py", "transit.py", "transit.csv", "transit.txt",
                  "light_curve.pgm", "report.txt", "notes.md")


@check("transit.py defines at least three functions")
def functions():
    functions_in("transit.py", 3)


@check("transit.csv has time and flux, with at least three hundred rows")
def rows():
    table = read_csv("transit.csv")
    header = [cell.strip().lower() for cell in table[0]]
    if header != ["time", "flux"]:
        raise Fail("transit.csv header is %s; expected time,flux" % ",".join(header))
    data = table[1:]
    if len(data) < 300:
        raise Fail("only %d rows; the light curve has three hundred steps" % len(data))
    for number, row in enumerate(data, start=2):
        if len(row) != 2:
            raise Fail("line %d has %d cells, two expected" % (number, len(row)))
    return data


@check("every flux is between 0.8 and 1.2")
def flux_range():
    for number, row in enumerate(rows(), start=2):
        try:
            value = float(row[1])
        except ValueError:
            raise Fail("line %d of transit.csv has a flux that is not a number" % number)
        if value < 0.8 or value > 1.2:
            raise Fail("line %d has a flux of %g, outside 0.8..1.2" % (number, value))


@check("the curve contains a dip")
def dip():
    values = [float(row[1]) for row in rows()]
    if min(values) > 0.999:
        raise Fail("the smallest flux is %.4f; a transit must go below 0.999"
                   % min(values))


@check("transit.txt reports a depth that matches the curve")
def depth():
    text = read_text("transit.txt")
    found = re.search(r"depth\s*[:=]\s*([0-9.]+)", text)
    if not found:
        raise Fail("transit.txt has no line with depth")
    reported = float(found.group(1))
    measured = 1.0 - min(float(row[1]) for row in rows())
    if abs(reported - measured) > 0.005:
        raise Fail("transit.txt says %.4f, but 1 - min(flux) is %.4f"
                   % (reported, measured))
    for word in ("duration", "expected_depth"):
        if word not in text:
            raise Fail("transit.txt has no line with %s" % word)


@check("light_curve.pgm is a 600 by 200 PGM picture")
def image():
    picture = read_pnm("light_curve.pgm")
    if picture["magic"] != "P2":
        raise Fail("light_curve.pgm is %s; the plot uses the PGM format P2"
                   % picture["magic"])
    if (picture["width"], picture["height"]) != (600, 200):
        raise Fail("the picture is %dx%d; the brief asks for 600x200"
                   % (picture["width"], picture["height"]))


@check("notes.md has the research note on random")
def notes():
    require_notes("## The New Thing – random")


scan_sources(["dict("])


if __name__ == "__main__":
    sys.exit(main())
