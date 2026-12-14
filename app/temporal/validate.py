# app/temporal/validate.py
"""Kiem toan ven phien ban (spec 004 FR-015) - loi nao cung chan dung kho."""
from collections import defaultdict


def validate_versions(versions, spans) -> list[str]:
    errors: list[str] = []
    by_article = defaultdict(list)
    for v in versions:
        by_article[v.article_id].append(v)
    for aid, vs in by_article.items():
        vs.sort(key=lambda v: v.tu)
        for v in vs:
            if v.tu <= 0:
                errors.append(f"{aid}: thieu ngay bat dau")
            elif v.tu >= v.den:
                errors.append(f"{aid}: khoang rong {v.tu}..{v.den}")
        for a, b in zip(vs, vs[1:]):
            if b.tu < a.den:
                errors.append(f"{aid}: chong lan {a.version_id} / {b.version_id}")
            elif b.tu > a.den:
                errors.append(f"{aid}: ho {a.den}..{b.tu}")
        span = spans.get(vs[0].doc_id)
        if span and vs[-1].den > span.den:
            errors.append(f"{aid}: vuot qua ngay het hieu luc van ban {span.den}")
    return errors
