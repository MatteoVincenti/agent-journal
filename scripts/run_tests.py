"""Run the whole test suite in parts at the same time: python3 -m scripts.run_tests PARTS"""

import argparse
import subprocess
import sys
import threading
import unittest


def every_test(suite):
    """Yield single tests in their order. The tests of a class stay together, so its fixtures run once in each part."""
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from every_test(item)
        else:
            yield item


def run_part(part, parts):
    """Run one test in PARTS. An empty part fails, because it proves nothing."""
    tests = list(every_test(unittest.defaultTestLoader.discover("tests")))
    chosen = tests[part - 1::parts]
    print(f"{len(chosen)} of {len(tests)} tests.", flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(chosen))
    return bool(chosen) and result.wasSuccessful()


def show(process, name):
    for line in process.stdout:
        print(name, line, end="", flush=True)


def run_all(parts):
    """Start every part, show each line with the name of its part and wait for all of them."""
    started = []
    for part in range(1, parts + 1):
        command = [sys.executable, "-m", "scripts.run_tests", str(parts), "--part", str(part)]
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
        reader = threading.Thread(target=show, args=(process, f"{part}/{parts}"))
        reader.start()
        started.append((part, process, reader))
    failed = []
    for part, process, reader in started:
        reader.join()
        if process.wait():
            failed.append(f"{part}/{parts}")
    print(f"Failed parts: {', '.join(failed)}. Search the lines above for FAIL and ERROR." if failed else "Every part passed.")
    return not failed


def main():
    parser = argparse.ArgumentParser(prog="python3 -m scripts.run_tests", description=__doc__)
    parser.add_argument("parts", type=int, help="how many parts run at the same time; no more than the cores of the computer")
    parser.add_argument("--part", type=int, help="run only this one")
    args = parser.parse_args()
    if args.parts < 1 or args.part is not None and not 1 <= args.part <= args.parts:
        parser.error("PARTS starts at 1, and --part goes from 1 to PARTS")
    return 0 if (run_all(args.parts) if args.part is None else run_part(args.part, args.parts)) else 1


if __name__ == "__main__":
    sys.exit(main())
