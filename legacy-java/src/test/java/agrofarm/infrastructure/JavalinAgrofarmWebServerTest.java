package agrofarm.infrastructure;

import agrofarm.Field;
import agrofarm.TechOperationStore;
import agrofarm.config.FieldIdentityModule;
import agrofarm.controller.AgrofarmController;
import agrofarm.persistence.SQLiteTechOperationStore;
import agrofarm.view.AgrofarmWebView;
import com.google.inject.AbstractModule;
import com.google.inject.Guice;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.net.ServerSocket;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.DriverManager;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class JavalinAgrofarmWebServerTest {
    @TempDir
    Path temporaryDirectory;

    private Connection connection;
    private JavalinAgrofarmWebServer server;
    private HttpClient client;
    private int port;

    @BeforeEach
    void startServer() throws Exception {
        connection = DriverManager.getConnection("jdbc:sqlite:" + temporaryDirectory.resolve("http.db"));
        TechOperationStore store = new SQLiteTechOperationStore(connection);
        Field field = Guice.createInjector(new AbstractModule() {
            @Override
            protected void configure() {
                bind(TechOperationStore.class).toInstance(store);
            }
        }).createChildInjector(new FieldIdentityModule("F-01", "Північне поле")).getInstance(Field.class);
        try (ServerSocket socket = new ServerSocket(0)) {
            port = socket.getLocalPort();
        }
        server = new JavalinAgrofarmWebServer();
        server.start(new AgrofarmController(field, new AgrofarmWebView()), port);
        client = HttpClient.newHttpClient();
    }

    @AfterEach
    void stopServer() throws Exception {
        if (server != null) {
            server.stop();
        }
        if (connection != null) {
            connection.close();
        }
    }

    @Test
    void servesStaticPageAndCrudRoutes() throws Exception {
        HttpResponse<String> page = send("GET", "/", null);
        assertEquals(200, page.statusCode());
        assertTrue(page.body().contains("Технічні операції"));
        HttpResponse<String> script = send("GET", "/script.js", null);
        assertTrue(script.body().contains("cell.textContent = value"));
        assertTrue(!script.body().contains("innerHTML"));

        HttpResponse<String> empty = send("GET", "/api/agrofarm", null);
        assertEquals(200, empty.statusCode());
        assertEquals("[]", empty.body());

        HttpResponse<String> created = send("POST", "/api/agrofarm",
                "{\"operationId\":\"OP-1\",\"operationType\":\"<img src=x>\"}");
        assertEquals(201, created.statusCode());

        HttpResponse<String> read = send("GET", "/api/agrofarm", null);
        assertEquals(200, read.statusCode());
        assertTrue(read.body().contains("<img src=x>"));

        assertEquals(409, send("PUT", "/api/agrofarm/OP-1",
                "{\"operationId\":\"OP-2\",\"operationType\":\"сівба\"}").statusCode());
        assertEquals(200, send("PUT", "/api/agrofarm/OP-1",
                "{\"operationId\":\"OP-1\",\"operationType\":\"сівба\"}").statusCode());
        assertEquals(200, send("DELETE", "/api/agrofarm/OP-1", null).statusCode());
        assertEquals(404, send("DELETE", "/api/agrofarm/OP-1", null).statusCode());
    }

    @Test
    void reportsMalformedJsonAsClientErrorWithMessage() throws Exception {
        HttpResponse<String> response = send("POST", "/api/agrofarm", "{");
        HttpResponse<String> nullBody = send("POST", "/api/agrofarm", "null");
        HttpResponse<String> trailingContent = send("POST", "/api/agrofarm",
                "{\"operationId\":\"OP-1\",\"operationType\":\"оранка\"} trailing");

        assertEquals(400, response.statusCode());
        assertTrue(response.body().contains("\"message\""));
        assertEquals(400, nullBody.statusCode());
        assertEquals(400, trailingContent.statusCode());
    }

    private HttpResponse<String> send(String method, String path, String body) throws Exception {
        HttpRequest.Builder request = HttpRequest.newBuilder(URI.create("http://localhost:" + port + path));
        if (body == null) {
            request.method(method, HttpRequest.BodyPublishers.noBody());
        } else {
            request.header("Content-Type", "application/json")
                    .method(method, HttpRequest.BodyPublishers.ofString(body));
        }
        return client.send(request.build(), HttpResponse.BodyHandlers.ofString());
    }
}
