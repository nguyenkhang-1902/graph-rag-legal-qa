from unittest.mock import MagicMock

from app.graph_store.upsert import mark_amending_articles, upsert_version_amends, upsert_versions
from app.temporal.versions import Version

V = Version("d_dieu-1@20250701", "d_dieu-1", "d", "1", 20250701, 99991231, "sua_doi", "Điều 1. X\n1. Y",
            "s", "s_dieu-1")


def test_upsert_versions_merges_with_has_version():
    c = MagicMock()
    upsert_versions(c, [V])
    q, kw = c.run.call_args.args[0], c.run.call_args.kwargs
    assert "MERGE (v:ArticleVersion {version_id: row.version_id})" in q and "HAS_VERSION" in q
    assert kw["rows"][0]["tu"] == 20250701 and len(kw["rows"][0]["preview"]) <= 200


def test_amends_only_for_amended_versions_and_mark():
    c = MagicMock()
    upsert_version_amends(c, [V, Version("d_dieu-2@1", "d_dieu-2", "d", "2", 1, 2, "goc", "x")])
    assert [r["version_id"] for r in c.run.call_args.kwargs["rows"]] == ["d_dieu-1@20250701"]
    mark_amending_articles(c, ["s_dieu-1"])
    assert "la_dieu_sua_doi = true" in c.run.call_args.args[0]
