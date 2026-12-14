"""Loc ung vien truy hoi theo ngay ap dung: giu Dieu ngoai kho (khong co phien ban)
hoac co phien ban hieu luc tai `as_of`; bo Dieu chi co ban het/chua hieu luc."""
from app.retrieval import embedder


def filter_valid_versions(ids: list[str], as_of: int) -> tuple[list[str], dict[str, dict]]:
    """-> (ids giu lai theo thu tu cu, {article_id: phien ban hieu luc tai as_of})."""
    versions = embedder.get_versions(ids)
    kept, picked = [], {}
    for article_id in ids:
        if article_id not in versions:
            kept.append(article_id)
        elif (version := embedder.pick_version(versions[article_id], as_of)) is not None:
            kept.append(article_id)
            picked[article_id] = version
    return kept, picked
