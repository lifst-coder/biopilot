"""Knowledge graph ``shares_conditions`` edges: each experiment's top-k most similar.

:func:`knowledge_graph.top_k_pairs` keeps a pair when it is among the ``k`` best of at
least one of its two experiments (score descending, smaller id first on ties), so the
edge count is bounded by ``k · n``; ``k`` comes from ``BIOPILOT_KG_SIMILARITY_TOP_K``
(``0`` = every pair). The research graph (``/graph?relations=shares_conditions``) is not
limited.
"""

from __future__ import annotations

import random
from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.db import Database
from app.eln import service as eln
from app.eln.schemas import ConditionBlock, ExperimentCreate
from app.main import create_app
from app.memory import knowledge_graph as kg
from app.memory import service

Pair = tuple[int, int, float]


def _random_pairs(seed: int, n: int = 60, density: float = 0.4) -> list[Pair]:
    rng = random.Random(seed)
    pairs = [
        (a, b, round(rng.choice([0.9, 0.925, 0.95, 0.975, 1.0, rng.uniform(0.9, 1)]), 4))
        for a in range(1, n)
        for b in range(a + 1, n + 1)
        if rng.random() < density
    ]
    return pairs


def _top(pairs: list[Pair], exp_id: int, k: int) -> set[tuple[int, int]]:
    """Brute-force top-k of one experiment: sort every neighbour by (-score, id)."""
    mine = [(-s, b if a == exp_id else a) for a, b, s in pairs if exp_id in (a, b)]
    return {(min(exp_id, o), max(exp_id, o)) for _, o in sorted(mine)[:k]}


@pytest.mark.parametrize("seed", range(5))
@pytest.mark.parametrize("k", [1, 2, 5, 10])
def test_top_k_pairs_keeps_exactly_the_union_of_per_experiment_top_k(seed: int, k: int) -> None:
    pairs = _random_pairs(seed)
    kept = kg.top_k_pairs(pairs, k)
    ids = {x for a, b, _ in pairs for x in (a, b)}
    expected = set().union(*(_top(pairs, i, k) for i in ids))
    assert {(a, b) for a, b, _ in kept} == expected
    assert kept == [p for p in pairs if (p[0], p[1]) in expected]  # order and scores kept
    assert len(kept) <= k * len(ids)
    linked = {x for a, b, _ in kept for x in (a, b)}
    assert linked == ids  # nobody with a similar experiment loses every edge


def test_top_k_none_keeps_every_pair() -> None:
    pairs = _random_pairs(1)
    assert kg.top_k_pairs(pairs, None) == pairs
    assert kg.top_k_pairs([], 3) == []


def test_configure_rejects_k_below_one(db: Database) -> None:
    with pytest.raises(ValueError):
        kg.configure(db.engine, similarity_top_k=0)


def _crowded_project(session: Session) -> int:
    """One project whose 12 experiments are all similar to each other (≥ 0.9)."""
    pid = eln.list_projects(session)[0].id
    for i in range(12):
        eln.create_experiment(
            session,
            pid,
            ExperimentCreate(
                code=f"#K{i:02d}",
                title=f"k {i}",
                performed_on=date(2026, 5, 1),
                raw_note="n",
                condition_block=ConditionBlock(
                    matrix="apple", cleanup_sorbent="PSA", ph=5.0 + i / 100, sample_mass_g=10
                ),
            ),
        )
    session.commit()
    return pid


def _shares(session: Session, pid: int) -> int:
    graph = service.get_knowledge_graph(session, pid)
    return sum(1 for e in graph.edges if e.relation == "shares_conditions")


def test_configured_k_bounds_the_knowledge_graph_only(
    session: Session, seeded: dict[str, int]
) -> None:
    pid = _crowded_project(session)
    engine = session.get_bind()
    try:
        service.configure_knowledge_graph(engine, similarity_top_k=0)  # every pair
        all_pairs = _shares(session, pid)
        service.configure_knowledge_graph(engine, similarity_top_k=2)  # drops the cache
        bounded = _shares(session, pid)
        research = service.get_graph(session, pid, ["shares_conditions"])
    finally:
        service.configure_knowledge_graph(engine, similarity_top_k=kg.DEFAULT_SIMILARITY_TOP_K)
        kg.reset_cache()
    exps = len(eln.list_experiments(session, pid))
    assert all_pairs >= 66  # the 12 crowded experiments alone are 12·11/2 pairs
    assert bounded <= 2 * exps < all_pairs
    assert sum(1 for e in research.edges if e.relation == "shares_conditions") == all_pairs


def test_setting_reaches_the_api() -> None:
    counts: dict[int, int] = {}
    for k in (1, 0):
        settings = Settings(auto_seed=True, anthropic_api_key=None, kg_similarity_top_k=k)
        with TestClient(create_app(settings, Database("sqlite://"))) as client:
            pid = client.get("/api/eln/projects").json()[0]["id"]
            body = client.get(f"/api/memory/projects/{pid}/knowledge-graph").json()
            counts[k] = sum(1 for e in body["edges"] if e["relation"] == "shares_conditions")
            research = client.get(
                f"/api/memory/projects/{pid}/graph?relations=shares_conditions"
            ).json()
            every_pair = sum(1 for e in research["edges"] if e["relation"] == "shares_conditions")
            exps = sum(1 for n in body["nodes"] if n["type"] == "experiment")
    kg.reset_cache()
    assert counts[0] == every_pair  # 0 = no limit, same pairs as the research graph
    assert 0 < counts[1] <= exps and counts[1] < counts[0]
