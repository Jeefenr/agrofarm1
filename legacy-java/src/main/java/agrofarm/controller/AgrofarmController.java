package agrofarm.controller;

import agrofarm.Field;
import agrofarm.OperationResult;
import agrofarm.TechOperation;
import agrofarm.view.AgrofarmWebView;
import agrofarm.view.AgrofarmWebView.WebResponse;

import java.util.Objects;

public class AgrofarmController {
    private final Field field;
    private final AgrofarmWebView view;

    public AgrofarmController(Field field, AgrofarmWebView view) {
        this.field = Objects.requireNonNull(field);
        this.view = Objects.requireNonNull(view);
    }

    public WebResponse readOperations() {
        return view.read(field.readOperations());
    }

    public WebResponse createOperation(String operationId, String operationType) {
        try {
            return view.created(field.createOperation(new TechOperation(operationId, operationType)));
        } catch (IllegalArgumentException e) {
            return view.invalidRequest(e.getMessage());
        }
    }

    public WebResponse updateOperation(String pathOperationId, String operationId, String operationType) {
        try {
            OperationResult result = field.updateOperation(pathOperationId,
                    new TechOperation(operationId, operationType));
            return view.updated(result);
        } catch (IllegalArgumentException e) {
            return view.invalidRequest(e.getMessage());
        }
    }

    public WebResponse deleteOperation(String operationId) {
        return view.deleted(field.deleteOperation(operationId));
    }
}
