package agrofarm.controller;

import agrofarm.Field;
import agrofarm.OperationRecord;
import agrofarm.TechOperationStore;
import agrofarm.config.FieldIdentityModule;
import agrofarm.view.AgrofarmWebView;
import agrofarm.view.AgrofarmWebView.Message;
import agrofarm.view.AgrofarmWebView.WebResponse;
import com.google.inject.AbstractModule;
import com.google.inject.Guice;
import org.junit.jupiter.api.Test;

import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertInstanceOf;

class AgrofarmControllerTest {
    @Test
    void createsReadsUpdatesAndDeletesThroughTheModel() {
        InMemoryStore store = new InMemoryStore();
        AgrofarmController controller = createController(store);

        WebResponse created = controller.createOperation("OP-1", "оранка");
        assertEquals(201, created.statusCode());
        assertEquals("Технічну операцію додано.", assertInstanceOf(Message.class, created.body()).message());

        WebResponse read = controller.readOperations();
        assertEquals(200, read.statusCode());
        assertEquals(List.of(new OperationRecord("OP-1", "оранка", "NOT_PLANNED", "F-01")), read.body());

        WebResponse updated = controller.updateOperation("OP-1", "OP-1", "культивація");
        assertEquals(200, updated.statusCode());
        assertEquals(List.of(new OperationRecord("OP-1", "культивація", "NOT_PLANNED", "F-01")), store.records);

        WebResponse deleted = controller.deleteOperation("OP-1");
        assertEquals(200, deleted.statusCode());
        assertEquals(404, controller.deleteOperation("OP-1").statusCode());
    }

    @Test
    void mapsInvalidDuplicateAndStorageFailuresToDistinctResponses() {
        InMemoryStore store = new InMemoryStore();
        AgrofarmController controller = createController(store);

        assertEquals(400, controller.createOperation("", "оранка").statusCode());
        assertEquals(201, controller.createOperation("OP-1", "оранка").statusCode());
        assertEquals(409, controller.createOperation("OP-1", "сівба").statusCode());

        store.failReads = true;
        assertEquals(503, controller.readOperations().statusCode());
    }

    @Test
    void rejectsChangingIdentifierAndOperationsOwnedByAnotherField() {
        InMemoryStore store = new InMemoryStore();
        store.records.add(new OperationRecord("OP-OTHER", "оранка", "PLANNED", "F-02"));
        AgrofarmController controller = createController(store);

        assertEquals(409, controller.updateOperation("OP-OTHER", "OP-CHANGED", "сівба").statusCode());
        assertEquals(404, controller.updateOperation("OP-OTHER", "OP-OTHER", "сівба").statusCode());
        assertEquals(404, controller.deleteOperation("OP-OTHER").statusCode());
        assertEquals(List.of(new OperationRecord("OP-OTHER", "оранка", "PLANNED", "F-02")), store.records);
    }

    private AgrofarmController createController(InMemoryStore store) {
        Field field = Guice.createInjector(new AbstractModule() {
            @Override
            protected void configure() {
                bind(TechOperationStore.class).toInstance(store);
            }
        }).createChildInjector(new FieldIdentityModule("F-01", "Північне поле")).getInstance(Field.class);
        return new AgrofarmController(field, new AgrofarmWebView());
    }

    private static class InMemoryStore implements TechOperationStore {
        private final List<OperationRecord> records = new ArrayList<>();
        private boolean failReads;

        @Override
        public void save(OperationRecord record) {
            records.removeIf(existing -> existing.operationId().equals(record.operationId()));
            records.add(record);
        }

        @Override
        public List<OperationRecord> findAll() throws SQLException {
            if (failReads) {
                throw new SQLException("database unavailable");
            }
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
                OperationRecord current = records.get(i);
                if (current.operationId().equals(operationId)) {
                    records.set(i, new OperationRecord(operationId, operationType, current.status(), current.fieldId()));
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
