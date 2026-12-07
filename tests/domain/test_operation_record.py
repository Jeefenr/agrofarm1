from agrofarm.domain.operation_record import OperationRecord


def test_each_operation_record_field_is_required():
    invalid_values = (
        ("", "Оранка", "NOT_PLANNED", "F-01"),
        ("OP-1", "", "NOT_PLANNED", "F-01"),
        ("OP-1", "Оранка", "", "F-01"),
        ("OP-1", "Оранка", "NOT_PLANNED", ""),
    )

    for values in invalid_values:
        try:
            OperationRecord(*values)
            assert False
        except ValueError:
            pass

    record = OperationRecord("OP-1", "Оранка", "NOT_PLANNED", "F-01")
    assert record.operation_id == "OP-1"
