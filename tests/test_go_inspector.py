# -*- coding: utf-8 -*-
#
# Copyright (c) nexB Inc. and others. All rights reserved.
# ScanCode is a trademark of nexB Inc.
# SPDX-License-Identifier: Apache-2.0
# See http://www.apache.org/licenses/LICENSE-2.0 for the license text.
# See https://github.com/nexB/g-inspector for support or download.
# See https://aboutcode.org for more information about nexB OSS projects.
#

import json
import os
import re
from pathlib import Path
from unittest import mock

import pytest
from commoncode.testcase import FileDrivenTesting
from scancode.cli_test_utils import check_json
from scancode.cli_test_utils import check_json_scan
from scancode.cli_test_utils import run_scan_click
from scancode_config import REGEN_TEST_FIXTURES

from go_inspector import binary
from go_inspector.binary import _collect_go_package_from_data
from go_inspector.binary import collect_and_parse_symbols
from go_inspector.binary import collect_go_package
from go_inspector.binary import get_goresym_location

test_env = FileDrivenTesting()
test_env.test_data_dir = os.path.join(os.path.dirname(__file__), "data")


@pytest.mark.parametrize(
    "machine, filename",
    [
        ("x86_64", "GoReSym_lin"),
        ("aarch64", "GoReSym_lin_arm64"),
    ],
)
def test_get_goresym_location_selects_the_linux_machine_executable(machine, filename):
    with (
        mock.patch("platform.system", return_value="Linux"),
        mock.patch("platform.machine", return_value=machine),
    ):
        location = Path(get_goresym_location())
    assert location.relative_to(Path(binary.__file__).parent) == Path("bin", filename)
    assert location.is_file()


@pytest.mark.parametrize(
    "system, machine",
    [
        ("Linux", "ppc64le"),
        ("Darwin", "arm64"),
        ("Darwin", "x86_64"),
    ],
)
def test_get_goresym_location_raises_on_unsupported_platform(system, machine):
    expected_message = (
        f"GoReSym is not available on {system} {machine}: "
        "only Linux on x86_64, aarch64 is supported."
    )
    with (
        mock.patch("platform.system", return_value=system),
        mock.patch("platform.machine", return_value=machine),
        pytest.raises(Exception, match=re.escape(expected_message)),
    ):
        get_goresym_location()


def test_collect_and_parse_symbols_with_plain_windows_exe():
    go_binary = test_env.get_test_loc("plain_windows.exe")
    assert collect_and_parse_symbols(go_binary) == {}


def test_collect_and_parse_symbols_with_plain_elf():
    go_binary = test_env.get_test_loc("plain_arm_gentoo_elf")
    assert collect_and_parse_symbols(go_binary) == {}


def test_collect_and_parse_symbols_with_plain_macho_universal():
    # Built with `clang -arch x86_64 -arch arm64` from an empty C `main()`
    go_binary = test_env.get_test_loc("plain_macho_universal")
    assert collect_and_parse_symbols(go_binary) == {}


def test_collect_go_package_with_plain_elf():
    go_binary = test_env.get_test_loc("plain_arm_gentoo_elf")
    assert list(collect_go_package(go_binary)) == []


def test_collect_and_parse_symbols_with_truncated_go_binary():
    go_binary = test_env.get_test_loc("basic/app_lin_exe")
    # The path is in the GoReSym error: it must not be taken for a non-Go binary
    misleading_directory = Path(test_env.get_temp_dir()) / "no valid pclntab found"
    misleading_directory.mkdir()
    truncated_binary = misleading_directory / "app_lin_exe"
    with open(go_binary, "rb") as source, open(truncated_binary, "wb") as truncated:
        truncated.write(source.read(200_000))
    with pytest.raises(Exception, match="unrecognized object file"):
        collect_and_parse_symbols(truncated_binary)


@pytest.mark.parametrize(
    "exe_path",
    [
        "basic/app_lin_exe",
        "basic/app_mac_exe",
        "basic/app_win_exe",
        "basic/app_lin_exe_stripped",
    ],
)
def test_collect_and_parse_symbols_with_mini_go_app_linux(exe_path):
    go_binary = test_env.get_test_loc(exe_path)
    expected = f"{go_binary}-collect_and_parse_symbols.json"
    results = collect_and_parse_symbols(go_binary)
    check_json(expected, results, regen=REGEN_TEST_FIXTURES)


def test_collect_and_parse_symbols_with_large_go_app_linux():
    go_binary = test_env.get_test_loc("GoReSym_lin")
    expected = test_env.get_test_loc(
        f"GoReSym_lin-collect_and_parse_symbols.json", must_exist=False
    )
    results = collect_and_parse_symbols(go_binary)
    check_json(expected, results, regen=REGEN_TEST_FIXTURES)


def test_scancode_plugin_with_go_symbol_option():
    test_file = test_env.get_test_loc("basic/app_lin_exe", copy=True)
    result_file = test_env.get_temp_file("json")
    args = ["--go-symbol", test_file, "--json", result_file]
    run_scan_click(args)
    expected = test_env.get_test_loc("basic/app_lin_exe-scancode.expected.json", must_exist=False)
    check_json_scan(expected, result_file, regen=REGEN_TEST_FIXTURES)


def test_collect_go_package_with_large_go_app_linux():
    go_binary = test_env.get_test_loc("GoReSym_lin")
    expected = test_env.get_test_loc("packages/GoReSym_lin-expected.json", must_exist=False)
    results = [p.to_dict() for p in collect_go_package(location=go_binary)]
    check_json(expected, results, regen=REGEN_TEST_FIXTURES)


def test_collect_go_package_from_data_with_large_go_app_linux():
    with open(test_env.get_test_loc("packages/otelcol-contrib.exe.json")) as gbd:
        go_binary_data = json.load(gbd)
    expected = test_env.get_test_loc("packages/otelcol-contrib.exe-expected.json", must_exist=False)
    results = [
        pd.to_dict()
        for pd in _collect_go_package_from_data(go_data=go_binary_data, location="some/fake/loc")
    ]
    check_json(expected, results, regen=REGEN_TEST_FIXTURES)


def test_collect_go_package_from_data_with_large_go_app_linux2():
    with open(test_env.get_test_loc("packages/tidb-server.json")) as gbd:
        go_binary_data = json.load(gbd)
    expected = test_env.get_test_loc("packages/tidb-server-expected.json", must_exist=False)
    results = [
        pd.to_dict()
        for pd in _collect_go_package_from_data(go_data=go_binary_data, location="some/fake/loc")
    ]
    check_json(expected, results, regen=REGEN_TEST_FIXTURES)
