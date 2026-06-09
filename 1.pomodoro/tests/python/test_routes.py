from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app import create_app


def test_get_index_returns_200() -> None:
    app = create_app()
    app.config["TESTING"] = True
    client = app.test_client()

    response = client.get("/")

    assert response.status_code == 200


def test_get_index_includes_expected_ui_texts() -> None:
    app = create_app()
    app.config["TESTING"] = True
    client = app.test_client()

    response = client.get("/")
    html = response.get_data(as_text=True)

    assert "ポモドーロタイマー" in html
    assert "作業中" in html
    assert "25:00" in html
    assert "開始" in html
    assert "リセット" in html