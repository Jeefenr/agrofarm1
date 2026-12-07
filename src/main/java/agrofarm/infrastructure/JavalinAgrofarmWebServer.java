package agrofarm.infrastructure;

import agrofarm.controller.AgrofarmController;
import agrofarm.view.AgrofarmWebView.WebResponse;
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.ObjectMapper;
import io.javalin.Javalin;
import io.javalin.http.Context;

public class JavalinAgrofarmWebServer implements AgrofarmWebServer {
    private final ObjectMapper objectMapper = new ObjectMapper()
            .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private Javalin app;

    @Override
    public void start(AgrofarmController controller, int port) {
        app = Javalin.create(config -> config.staticFiles.add("/public"));
        app.get("/api/agrofarm", context -> write(context, controller.readOperations()));
        app.post("/api/agrofarm", context -> {
            OperationRequest request = readRequest(context);
            if (request == null) {
                return;
            }
            write(context, controller.createOperation(request.operationId(), request.operationType()));
        });
        app.put("/api/agrofarm/{id}", context -> {
            OperationRequest request = readRequest(context);
            if (request == null) {
                return;
            }
            write(context, controller.updateOperation(context.pathParam("id"),
                    request.operationId(), request.operationType()));
        });
        app.delete("/api/agrofarm/{id}", context ->
                write(context, controller.deleteOperation(context.pathParam("id"))));
        app.start(port);
    }

    @Override
    public void stop() {
        if (app != null) {
            app.stop();
            app = null;
        }
    }

    private OperationRequest readRequest(Context context) {
        try {
            OperationRequest request = objectMapper.readValue(context.body(), OperationRequest.class);
            if (request == null) {
                write(context, new WebResponse(400, new ErrorMessage("Некоректний формат JSON-запиту.")));
            }
            return request;
        } catch (JsonProcessingException e) {
            write(context, new WebResponse(400, new ErrorMessage("Некоректний формат JSON-запиту.")));
            return null;
        }
    }

    private void write(Context context, WebResponse response) {
        try {
            context.status(response.statusCode()).contentType("application/json")
                    .result(objectMapper.writeValueAsString(response.body()));
        } catch (JsonProcessingException e) {
            throw new IllegalStateException("Не вдалося сформувати JSON-відповідь.", e);
        }
    }

    private record OperationRequest(String operationId, String operationType) {
    }

    private record ErrorMessage(String message) {
    }
}
