from agrofarm import demo_main


def test_create_app_composes_application_without_repository_database(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    app = demo_main.create_app()

    assert app is not None
    assert (tmp_path / "data" / "agrofarm.db").exists()
