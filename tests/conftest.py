import json

import pytest

from melvyna.demo import demo_manifest
from melvyna.providers import Model
from melvyna.scheduler import limits
from melvyna.storage import Journal


@pytest.fixture
def roster():
    return {k: Model.model_validate(v) for k, v in demo_manifest()["catalog"].items()}


@pytest.fixture
def book(tmp_path):
    m = demo_manifest()
    m["limits"] = limits(8)
    log = Journal.create(m, tmp_path)
    yield log
    log.close()


@pytest.fixture
def dataset():
    rows = [{"id": f"prob-{n:03d}", "latex": f"Question {n}"} for n in range(1, 11)]
    return {
        "batch3": json.dumps({"problems": rows}),
        "patch": json.dumps({"problems": [{"id": "prob-010", "latex": "corrected ten"}]}),
        "week2": r"other question \section{Problem C4}Graph question\end{document}secret-grader-sentinel",
        "prompt": "Header\nProve [Question]",
    }
