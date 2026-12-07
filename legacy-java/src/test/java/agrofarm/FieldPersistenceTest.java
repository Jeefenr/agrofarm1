package agrofarm;

import agrofarm.config.FieldIdentityModule;
import com.google.inject.AbstractModule;
import com.google.inject.Guice;
import com.google.inject.Injector;
import org.junit.jupiter.api.Test;

import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class FieldPersistenceTest {
    @Test
    void injectsStoreAndPersistsOwningFieldId() throws SQLException {
        RecordingStore store = new RecordingStore();
        Field field = createField(store);
        TechOperation operation = new TechOperation("OP-1", "оранка");
        field.addOperation(operation);

        field.saveOperation(operation);

        assertEquals(List.of(new OperationRecord("OP-1", "оранка", "NOT_PLANNED", "F-07")), store.records);
    }

    @Test
    void propagatesSaveFailureToCaller() {
        TechOperationStore failingStore = new TechOperationStore() {
            @Override
            public void save(OperationRecord record) throws SQLException {
                throw new SQLException("database unavailable");
            }

            @Override
            public List<OperationRecord> findAll() {
                return List.of();
            }

            @Override
            public boolean add(OperationRecord record) throws SQLException {
                return true;
            }

            @Override
            public boolean updateType(String operationId, String operationType) throws SQLException {
                return true;
            }

            @Override
            public boolean delete(String operationId) throws SQLException {
                return true;
            }
        };
        Field field = createField(failingStore);
        TechOperation operation = new TechOperation("OP-1", "оранка");
        field.addOperation(operation);

        assertThrows(SQLException.class, () -> field.saveOperation(operation));
    }

    @Test
    void retainsExplicitOperationIdWhenStatusChanges() {
        TechOperation operation = new TechOperation("OP-STABLE", "оранка");

        operation.plan();

        assertEquals("OP-STABLE", operation.getOperationId());
        assertEquals("PLANNED", operation.getStatus());
    }

    private Field createField(TechOperationStore store) {
        Injector parent = Guice.createInjector(new AbstractModule() {
            @Override
            protected void configure() {
                bind(TechOperationStore.class).toInstance(store);
            }
        });
        return parent.createChildInjector(new FieldIdentityModule("F-07", "Тестове поле"))
                .getInstance(Field.class);
    }

    private static class RecordingStore implements TechOperationStore {
        private final List<OperationRecord> records = new ArrayList<>();

        @Override
        public void save(OperationRecord record) {
            records.add(record);
        }

        @Override
        public List<OperationRecord> findAll() {
            return List.copyOf(records);
        }

        @Override
        public boolean add(OperationRecord record) {
            if (records.stream().anyMatch(existing -> existing.operationId().equals(record.operationId()))) {
                return false;
            }
            records.add(record);
            return true;
        }

        @Override
        public boolean updateType(String operationId, String operationType) {
            for (int i = 0; i < records.size(); i++) {
                OperationRecord record = records.get(i);
                if (record.operationId().equals(operationId)) {
                    records.set(i, new OperationRecord(operationId, operationType, record.status(), record.fieldId()));
                    return true;
                }
            }
            return false;
        }

        @Override
        public boolean delete(String operationId) {
            return records.removeIf(record -> record.operationId().equals(operationId));
        }
    }
}
