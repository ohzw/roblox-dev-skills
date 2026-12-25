#!/usr/bin/env python3

from __future__ import annotations

import unittest

import openapi_lookup

DOCUMENT = {
    "servers": [{"url": "https://apis.roblox.com"}],
    "paths": {
        "/cloud/v2/badge-things": {"get": {"summary": "List badge things"}},
        "/v1/badge-quota": {"get": {"summary": "Badge quota", "servers": [{"url": "https://badges.roblox.com"}]}},
        "/v1/badge-table#localizationtables.roblox.com": {
            "patch": {"summary": "Badge table", "servers": [{"url": "https://localizationtables.roblox.com"}]}
        },
    },
}
EXPECTED_URLS = {
    ("GET", "/cloud/v2/badge-things"): "https://apis.roblox.com/cloud/v2/badge-things",
    ("GET", "/v1/badge-quota"): "https://badges.roblox.com/v1/badge-quota",
    (
        "PATCH",
        "/v1/badge-table#localizationtables.roblox.com",
    ): "https://localizationtables.roblox.com/v1/badge-table",
}


class OperationUrlTests(unittest.TestCase):
    def test_operation_reports_the_host_that_serves_it(self) -> None:
        for (method, path), url in EXPECTED_URLS.items():
            with self.subTest(path=path):
                self.assertEqual(openapi_lookup.get_operation(DOCUMENT, path, method)["url"], url)

    def test_each_search_candidate_reports_its_own_host(self) -> None:
        result = openapi_lookup.search(DOCUMENT, "badge", 10, None, [])

        self.assertEqual({(c["method"], c["path"]): c["url"] for c in result["candidates"]}, EXPECTED_URLS)


if __name__ == "__main__":
    unittest.main()
