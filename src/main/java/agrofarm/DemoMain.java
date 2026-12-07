package agrofarm;

import agrofarm.config.FieldIdentityModule;
import agrofarm.controller.AgrofarmController;
import agrofarm.infrastructure.AgrofarmWebModule;
import agrofarm.infrastructure.AgrofarmWebServer;
import agrofarm.persistence.DatabaseModule;
import agrofarm.view.AgrofarmWebView;
import com.google.inject.Guice;
import com.google.inject.Injector;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

public class DemoMain {
    private DemoMain() {
    }

    public static void main(String[] args) throws IOException {
        System.setProperty("org.slf4j.simpleLogger.defaultLogLevel", "warn");
        Files.createDirectories(Path.of("target"));
        Injector injector = Guice.createInjector(
                new DatabaseModule(),
                new FieldIdentityModule("F-01", "Північне поле"),
                new AgrofarmWebModule());
        Field field = injector.getInstance(Field.class);
        AgrofarmController controller = new AgrofarmController(field, new AgrofarmWebView());
        AgrofarmWebServer webServer = injector.getInstance(AgrofarmWebServer.class);
        webServer.start(controller, 8080);
        System.out.println("Вебсервер AgroFarm запущено: http://localhost:8080/");
    }
}
