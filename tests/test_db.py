import os
import pytest

def test_new_product_returns_none(tmp_path):
    os.environ["DB_PATH"] = str(tmp_path / "test.db")
    from importlib import reload
    import db
    reload(db)
    db.init_db()
    assert db.get_stored_price("nonexistent") is None

def test_update_and_retrieve(tmp_path):
    os.environ["DB_PATH"] = str(tmp_path / "test.db")
    from importlib import reload
    import db
    reload(db)
    db.init_db()
    db.update_price("test-product", "Test Product", "http://example.com", 99.99)
    assert db.get_stored_price("test-product") == pytest.approx(99.99)

def test_price_history_recorded(tmp_path):
    os.environ["DB_PATH"] = str(tmp_path / "test.db")
    from importlib import reload
    import db
    reload(db)
    db.init_db()
    db.update_price("p2", "Product 2", "http://example.com", 200.00)
    db.update_price("p2", "Product 2", "http://example.com", 180.00)
    history = db.get_price_history("p2")
    assert len(history) == 2
    assert history[0]["price"] == pytest.approx(180.00)
