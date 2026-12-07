package agrofarm.view;

import agrofarm.OperationResult;

import java.util.List;

public class AgrofarmWebView {
    public WebResponse read(OperationResult result) {
        return result.success()
                ? new WebResponse(200, result.operations())
                : error(result);
    }

    public WebResponse created(OperationResult result) {
        return result.success() ? new WebResponse(201, message(result.message())) : error(result);
    }

    public WebResponse updated(OperationResult result) {
        return result.success() ? new WebResponse(200, message(result.message())) : error(result);
    }

    public WebResponse deleted(OperationResult result) {
        return result.success() ? new WebResponse(200, message(result.message())) : error(result);
    }

    public WebResponse invalidRequest(String message) {
        return new WebResponse(400, message(message));
    }

    private WebResponse error(OperationResult result) {
        int status = switch (result.failure()) {
            case INVALID_DATA -> 400;
            case NOT_FOUND -> 404;
            case CONFLICT -> 409;
            case STORAGE -> 503;
            case NONE -> 200;
        };
        return new WebResponse(status, message(result.message()));
    }

    private Message message(String text) {
        return new Message(text);
    }

    public record WebResponse(int statusCode, Object body) {
    }

    public record Message(String message) {
    }
}
