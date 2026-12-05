from __future__ import annotations

from collections.abc import Generator
from typing import Any

import pytest

from tests.contract._harness import LiveVerified


@pytest.hookimpl(wrapper=True)
def pytest_pyfunc_call(pyfuncitem: pytest.Function) -> Generator[None, Any, Any]:
    try:
        return (yield)
    except LiveVerified:
        return True
