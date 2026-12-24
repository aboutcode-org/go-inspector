#
# Copyright (c) nexB Inc. and others. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
# See http://www.apache.org/licenses/LICENSE-2.0 for the license text.
# See https://github.com/aboutcode-org/go-inspector for support or download.
# See https://aboutcode.org for more information about nexB OSS projects.
#

import pytest
from packageurl import PackageURL

from go_inspector.utils import get_urls
from go_inspector.utils import repository_download_url


@pytest.mark.parametrize(
    "purl, expected",
    [
        (
            "pkg:golang/cloud.google.com/go/monitoring@v1.17.0",
            "https://proxy.golang.org/cloud.google.com/go/monitoring/@v/v1.17.0.zip",
        ),
        # uppercase letters are escaped with a "!" in both the module path and the version
        (
            "pkg:golang/github.com/mandiant/GoReSym@v0.0.0-20240610210609-128f46b1611a",
            "https://proxy.golang.org/github.com/mandiant/!go!re!sym/@v/"
            "v0.0.0-20240610210609-128f46b1611a.zip",
        ),
        (
            "pkg:golang/github.com/foo/bar@v1.0.0-RC1",
            "https://proxy.golang.org/github.com/foo/bar/@v/v1.0.0-!r!c1.zip",
        ),
        # a module without a namespace
        (
            "pkg:golang/example.com@v1.0.0",
            "https://proxy.golang.org/example.com/@v/v1.0.0.zip",
        ),
    ],
)
def test_repository_download_url_uses_the_purl(purl, expected):
    assert repository_download_url(PackageURL.from_string(purl)) == expected


def test_repository_download_url_requires_a_version():
    assert repository_download_url(PackageURL.from_string("pkg:golang/github.com/foo/bar")) is None


def test_get_urls_download_url_follows_the_package():
    urls = get_urls("pkg:golang/github.com/mandiant/GoReSym@v1.2.3")
    assert urls["repository_download_url"] == (
        "https://proxy.golang.org/github.com/mandiant/!go!re!sym/@v/v1.2.3.zip"
    )
