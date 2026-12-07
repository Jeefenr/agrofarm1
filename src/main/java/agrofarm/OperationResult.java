package agrofarm;

import java.util.List;

public record OperationResult(boolean success, Failure failure, String message, List<OperationRecord> operations) {
    public OperationResult {
        operations = List.copyOf(operations);
    }

    public static OperationResult readSuccess(List<OperationRecord> operations) {
        return new OperationResult(true, Failure.NONE, "Операції завантажено.", operations);
    }

    public static OperationResult success(String message) {
        return new OperationResult(true, Failure.NONE, message, List.of());
    }

    public static OperationResult failure(Failure failure, String message) {
        return new OperationResult(false, failure, message, List.of());
    }

    public enum Failure {
        NONE,
        INVALID_DATA,
        NOT_FOUND,
        CONFLICT,
        STORAGE
    }
}
