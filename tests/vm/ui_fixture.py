#!/usr/bin/env python3
"""Show the real Boot Health page with a fixture root (#15).

The usability walkthrough (docs/kullanilabilirlik.md) runs every task in
"test data mode": the page from src/widget/BootHealthPage.py, unchanged,
but check.collect_state() and check.read_esp() answer from
tests/fixtures/roots/SCENARIO/expected.json instead of the machine.
Everyone then sees the same screen whatever their Secure Boot state.

    python3 ui_fixture.py SCENARIO [--esp fixture|pkexec]
    python3 ui_fixture.py real

--esp fixture  "Also inspect the EFI partition" returns the fixture's
               "esp" after one second, without a password (default).
--esp pkexec   the real pkexec password window is shown; if it is
               answered, the fixture's "esp" is used, otherwise the
               real reason (cancelled, denied) stays on the page.
--click N      press "Also inspect the EFI partition" N seconds after
               the window opens (scripted runs; no mouse needed).
real           no fixture: the page as it runs on this machine.

Needs GTK 3 (python3-gi), so it runs in the Pardus VM, not in CI.
Texts are translated if pardus-about.mo is installed for the locale.
"""

import argparse
import copy
import json
import locale
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
ROOTS = os.path.join(REPO, "tests", "fixtures", "roots")
sys.path.insert(0, os.path.join(REPO, "src"))

import gi  # noqa: E402

gi.require_version("Gtk", "3.0")
from gi.repository import GLib, Gtk  # noqa: E402

from util.boothealth import check  # noqa: E402

APPNAME = "pardus-about"


def fixture_state(scenario):
    with open(os.path.join(ROOTS, scenario, "expected.json")) as f:
        return json.load(f)["state"]


def use_fixture(scenario, esp_mode):
    state = fixture_state(scenario)
    esp = state.get("esp")
    first = copy.deepcopy(state)
    first["esp"] = None          # step 1 never has the EFI partition
    real_read_esp = check.read_esp

    def collect_state(root="/", kernel_release=None):
        return copy.deepcopy(first)

    def read_esp(run=None, helper=None):
        if esp_mode == "pkexec":
            real, reason = real_read_esp()
            if real is None:
                return None, reason
        else:
            time.sleep(1)
        if esp is None:
            return None, check.REASON_FAILED
        return copy.deepcopy(esp), None

    check.collect_state = collect_state
    check.read_esp = read_esp


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("scenario")
    parser.add_argument("--esp", choices=("fixture", "pkexec"),
                        default="fixture")
    parser.add_argument("--click", type=int, default=0)
    args = parser.parse_args(argv)

    locale.setlocale(locale.LC_ALL, "")
    locale.bindtextdomain(APPNAME, "/usr/share/locale")
    locale.textdomain(APPNAME)
    if args.scenario != "real":
        use_fixture(args.scenario, args.esp)

    # Imported after the patch: the page calls check.* at run time.
    from widget.BootHealthPage import BootHealthPage

    window = Gtk.Window(title="Önyükleme Sağlığı: " + args.scenario)
    window.set_default_size(1000, 600)
    window.maximize()
    window.connect("destroy", Gtk.main_quit)
    scrolled = Gtk.ScrolledWindow()
    page = BootHealthPage()
    scrolled.add(page)
    window.add(scrolled)
    window.show_all()
    page.start()
    if args.click:
        def click():
            page.ui_boot_health_esp_button.clicked()
            return False
        GLib.timeout_add_seconds(args.click, click)
    Gtk.main()


if __name__ == "__main__":
    main()
