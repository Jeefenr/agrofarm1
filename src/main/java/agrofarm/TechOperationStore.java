package agrofarm;

import java.sql.SQLException;
import java.util.List;

public interface TechOperationStore {
    void save(OperationRecord record) throws SQLException;

    List<OperationRecord> findAll() throws SQLException;

    boolean add(OperationRecord record) throws SQLException;

    boolean updateType(String operationId, String operationType) throws SQLException;

    boolean delete(String operationId) throws SQLException;
}
