from agrofarm.domain.tech_operation import TechOperation


def test_tech_operation_rejects_empty_values_and_preserves_type():
    try:
        TechOperation("", "Оранка")
        assert False
    except ValueError:
        pass

    operation = TechOperation("OP-1", "Оранка")
    try:
        operation.change_type("")
        assert False
    except ValueError:
        pass

    assert operation.operation_type == "Оранка"
    assert operation.status == "NOT_PLANNED"
