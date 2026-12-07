package agrofarm.infrastructure;

import agrofarm.controller.AgrofarmController;

public interface AgrofarmWebServer {
    void start(AgrofarmController controller, int port);

    void stop();
}
