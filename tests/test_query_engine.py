from app.intelligence.query_engine import QueryEngine


def test_query_engine_can_be_created():
    engine = QueryEngine()

    assert engine is not None
