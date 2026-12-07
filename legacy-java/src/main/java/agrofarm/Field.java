package agrofarm;

import com.google.inject.Inject;
import com.google.inject.name.Named;

import java.sql.SQLException;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;
import java.util.OptionalDouble;
import java.util.Set;

public class Field {
    private final String fieldId;
    private final String name;
    private final TechOperationStore operationStore;
    private final Map<String, String> cropBySeason = new LinkedHashMap<>();
    private final List<TechOperation> operations = new ArrayList<>();
    private final Map<String, Double> harvestBySeason = new LinkedHashMap<>();
    private final Set<String> recordedReceiptIds = new HashSet<>();
    private final Set<String> recordedHarvestKeys = new HashSet<>();

    @Inject
    public Field(@Named("fieldId") String fieldId, @Named("fieldName") String name,
                 TechOperationStore operationStore) {
        if (fieldId == null || fieldId.isBlank()) {
            throw new IllegalArgumentException("Ідентифікатор поля не може бути порожнім.");
        }
        if (name == null || name.isBlank()) {
            throw new IllegalArgumentException("Назва поля не може бути порожньою.");
        }
        this.fieldId = fieldId;
        this.name = name;
        this.operationStore = Objects.requireNonNull(operationStore, "Сховище операцій не задано.");
    }

    public void assignCropPlan(String season, String crop) {
        if (season == null || season.isBlank() || crop == null || crop.isBlank()) {
            System.out.println("Не вдалося запланувати культуру: потрібно вказати сезон і культуру.");
            return;
        }
        cropBySeason.put(season, crop);
        System.out.println("Для поля «" + name + "» на сезон " + season
                + " заплановано культуру «" + crop + "».");
    }

    public void addOperation(TechOperation operation) {
        if (operation == null) {
            throw new IllegalArgumentException("Технічну операцію не задано.");
        }
        operation.assignTo(this);
        if (!operations.contains(operation)) {
            operations.add(operation);
        }
    }

    public boolean hasOperation(TechOperation operation) {
        return operation != null && operation.belongsTo(this) && operations.contains(operation);
    }

    public void saveOperation(TechOperation operation) throws SQLException {
        if (!hasOperation(operation)) {
            throw new IllegalArgumentException("Технічна операція не належить цьому полю.");
        }
        operationStore.save(new OperationRecord(operation.getOperationId(), operation.getOperationType(),
                operation.getStatus(), fieldId));
    }

    public OperationResult readOperations() {
        try {
            List<OperationRecord> records = operationStore.findAll();
            operations.clear();
            for (OperationRecord record : records) {
                if (fieldId.equals(record.fieldId())) {
                    TechOperation operation = new TechOperation(record.operationId(), record.operationType());
                    operation.assignTo(this);
                    operations.add(operation);
                }
            }
            return OperationResult.readSuccess(records);
        } catch (SQLException e) {
            return OperationResult.failure(OperationResult.Failure.STORAGE,
                    "Не вдалося прочитати технічні операції зі сховища.");
        }
    }

    public OperationResult createOperation(TechOperation operation) {
        if (operation == null) {
            return OperationResult.failure(OperationResult.Failure.INVALID_DATA, "Технічну операцію не задано.");
        }
        if (!operation.canBeAssignedTo(this)) {
            return OperationResult.failure(OperationResult.Failure.CONFLICT,
                    "Технічна операція вже належить іншому полю.");
        }
        OperationRecord record = new OperationRecord(operation.getOperationId(), operation.getOperationType(),
                "NOT_PLANNED", fieldId);
        try {
            if (!operationStore.add(record)) {
                return OperationResult.failure(OperationResult.Failure.CONFLICT,
                        "Технічну операцію з таким ідентифікатором уже додано.");
            }
            operation.assignTo(this);
            operations.removeIf(existing -> existing.getOperationId().equals(operation.getOperationId()));
            operations.add(operation);
            return OperationResult.success("Технічну операцію додано.");
        } catch (SQLException e) {
            return OperationResult.failure(OperationResult.Failure.STORAGE,
                    "Не вдалося додати технічну операцію до сховища.");
        }
    }

    public OperationResult updateOperation(String operationId, TechOperation updatedOperation) {
        if (operationId == null || operationId.isBlank() || updatedOperation == null) {
            return OperationResult.failure(OperationResult.Failure.INVALID_DATA,
                    "Потрібно вказати ідентифікатор і тип технічної операції.");
        }
        if (!operationId.equals(updatedOperation.getOperationId())) {
            return OperationResult.failure(OperationResult.Failure.CONFLICT,
                    "Ідентифікатор технічної операції змінювати заборонено.");
        }

        try {
            OperationRecord existing = findOwnedRecord(operationId);
            if (existing == null) {
                return OperationResult.failure(OperationResult.Failure.NOT_FOUND, "Технічну операцію не знайдено.");
            }
            if (!operationStore.updateType(operationId, updatedOperation.getOperationType())) {
                return OperationResult.failure(OperationResult.Failure.NOT_FOUND, "Технічну операцію не знайдено.");
            }
            TechOperation operation = findCachedOperation(operationId);
            if (operation == null) {
                operation = new TechOperation(operationId, updatedOperation.getOperationType());
                operation.assignTo(this);
                operations.add(operation);
            } else {
                operation.changeType(updatedOperation.getOperationType());
            }
            return OperationResult.success("Тип технічної операції змінено.");
        } catch (SQLException e) {
            return OperationResult.failure(OperationResult.Failure.STORAGE,
                    "Не вдалося змінити технічну операцію у сховищі.");
        }
    }

    public OperationResult deleteOperation(String operationId) {
        if (operationId == null || operationId.isBlank()) {
            return OperationResult.failure(OperationResult.Failure.INVALID_DATA,
                    "Ідентифікатор технічної операції не може бути порожнім.");
        }
        try {
            if (findOwnedRecord(operationId) == null || !operationStore.delete(operationId)) {
                return OperationResult.failure(OperationResult.Failure.NOT_FOUND, "Технічну операцію не знайдено.");
            }
            operations.removeIf(operation -> operation.getOperationId().equals(operationId));
            return OperationResult.success("Технічну операцію видалено.");
        } catch (SQLException e) {
            return OperationResult.failure(OperationResult.Failure.STORAGE,
                    "Не вдалося видалити технічну операцію зі сховища.");
        }
    }

    private OperationRecord findOwnedRecord(String operationId) throws SQLException {
        return operationStore.findAll().stream()
                .filter(record -> record.operationId().equals(operationId) && record.fieldId().equals(fieldId))
                .findFirst()
                .orElse(null);
    }

    private TechOperation findCachedOperation(String operationId) {
        return operations.stream()
                .filter(operation -> operation.getOperationId().equals(operationId))
                .findFirst()
                .orElse(null);
    }

    public boolean recordHarvest(String receiptId, String season, double quantity) {
        return recordHarvest(receiptId, season, quantity, null);
    }

    public boolean recordHarvest(String receiptId, String season, double quantity, String sourceNote) {
        if (validateHarvest(receiptId, season, quantity).isPresent()) {
            return false;
        }
        recordedReceiptIds.add(receiptId);
        recordedHarvestKeys.add(harvestKey(season, quantity));
        harvestBySeason.merge(season, quantity, Double::sum);
        return true;
    }

    public Optional<String> validateHarvest(String receiptId, String season, double quantity) {
        if (season == null || season.isBlank()) {
            return Optional.of("не вказано сезон");
        }
        if (receiptId == null || receiptId.isBlank()) {
            return Optional.of("не вказано ідентифікатор квитанції");
        }
        if (!Double.isFinite(quantity) || quantity <= 0) {
            return Optional.of("кількість має бути додатною");
        }
        if (recordedReceiptIds.contains(receiptId)) {
            return Optional.of("ідентифікатор квитанції вже обліковано");
        }
        if (recordedHarvestKeys.contains(harvestKey(season, quantity))) {
            return Optional.of("таке надходження поля за сезон і кількістю вже обліковано");
        }
        return Optional.empty();
    }

    public OptionalDouble getHarvestForSeason(String season) {
        Double amount = harvestBySeason.get(season);
        return amount == null ? OptionalDouble.empty() : OptionalDouble.of(amount);
    }

    public boolean hasHarvestForSeason(String season) {
        return harvestBySeason.containsKey(season);
    }

    public String getFieldId() {
        return fieldId;
    }

    public String getName() {
        return name;
    }

    private String harvestKey(String season, double quantity) {
        return fieldId + "\u0000" + season + "\u0000" + Double.toHexString(quantity);
    }
}
