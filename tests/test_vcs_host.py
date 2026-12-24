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
from go_inspector.utils import get_vcs_based_urls
from go_inspector.utils import get_vcs_segments
from go_inspector.utils import source_purl


@pytest.mark.parametrize(
    "purl, expected",
    [
        ("pkg:golang/github.com/org/repo@v1.0.0", ("github", "org", "repo")),
        ("pkg:golang/gitlab.com/org/repo@v1.0.0", ("gitlab", "org", "repo")),
        ("pkg:golang/github.com/org/repo/v2@v2.0.0", ("github", "org", "repo")),
    ],
)
def test_get_vcs_segments_for_github_and_gitlab(purl, expected):
    assert get_vcs_segments(PackageURL.from_string(purl)) == expected


@pytest.mark.parametrize(
    "purl",
    [
        # hosts that merely start with the name of a supported host
        "pkg:golang/github.company.io/org/repo@v1.0.0",
        "pkg:golang/github.community/org/repo@v1.0.0",
        "pkg:golang/gitlab.com.example.net/org/repo@v1.0.0",
        "pkg:golang/github.computer/org/repo@v1.0.0",
    ],
)
def test_other_hosts_are_not_github_or_gitlab(purl):
    package_url = PackageURL.from_string(purl)
    assert get_vcs_segments(package_url) is None
    assert get_vcs_based_urls(package_url) == {}
    assert source_purl(package_url) is None
    urls = get_urls(purl)
    assert "source_packages" not in urls
    assert "vcs_url" not in urls
