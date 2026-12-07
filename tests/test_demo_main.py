from agrofarm import demo_main


def test_create_app_composes_application():
    app = demo_main.create_app()
    assert app is not None
