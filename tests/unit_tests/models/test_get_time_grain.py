# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.

from __future__ import annotations

from typing import Any

import pytest

from superset.common.query_object import QueryObject
from superset.models.helpers import ExploreMixin
from superset.superset_typing import Column


@pytest.mark.parametrize(
    ("columns", "extras", "expected"),
    [
        # The temporal axis is not the first column.
        (
            ["country", {"columnType": "BASE_AXIS", "timeGrain": "P1D"}],
            {},
            "P1D",
        ),
        # The temporal axis is the first column.
        (
            [{"columnType": "BASE_AXIS", "timeGrain": "P1M"}],
            {},
            "P1M",
        ),
        # A legacy chart carries its grain in extras, even when an adhoc
        # column comes first.
        (
            [{"columnType": "SERIES"}],
            {"time_grain_sqla": "P1W"},
            "P1W",
        ),
        # A stray timeGrain on a non-axis column does not win over the
        # BASE_AXIS column's grain.
        (
            [
                {"columnType": "SERIES", "timeGrain": "PT1H"},
                {"columnType": "BASE_AXIS", "timeGrain": "P1D"},
            ],
            {},
            "P1D",
        ),
        # A BASE_AXIS column without a grain falls back to extras.
        (
            [{"columnType": "BASE_AXIS"}],
            {"time_grain_sqla": "P1Y"},
            "P1Y",
        ),
        # No grain anywhere.
        (["country"], {}, None),
    ],
)
def test_get_time_grain(
    columns: list[Column],
    extras: dict[str, Any],
    expected: str | None,
) -> None:
    query_object = QueryObject(columns=columns, extras=extras)
    assert ExploreMixin.get_time_grain(query_object) == expected
