class FieldIdentityModule:
    def __init__(self, field_id: str = "F-01", field_name: str = "Північне поле") -> None:
        if field_id is None or not str(field_id).strip():
            raise ValueError("Ідентифікатор поля не може бути порожнім.")
        if field_name is None or not str(field_name).strip():
            raise ValueError("Назва поля не може бути порожньою.")
        self.field_id = str(field_id)
        self.field_name = str(field_name)
