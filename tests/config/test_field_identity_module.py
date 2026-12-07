from agrofarm.config.field_identity_module import FieldIdentityModule


def test_field_identity_rejects_empty_id_and_name():
    try:
        FieldIdentityModule("", "Північне поле")
        assert False
    except ValueError:
        pass

    try:
        FieldIdentityModule("F-01", "")
        assert False
    except ValueError:
        pass

    identity = FieldIdentityModule()
    assert identity.field_id == "F-01"
    assert identity.field_name == "Північне поле"
