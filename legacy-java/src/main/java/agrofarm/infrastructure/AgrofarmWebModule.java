package agrofarm.infrastructure;

import com.google.inject.AbstractModule;
import com.google.inject.Singleton;

public class AgrofarmWebModule extends AbstractModule {
    @Override
    protected void configure() {
        bind(AgrofarmWebServer.class).to(JavalinAgrofarmWebServer.class).in(Singleton.class);
    }
}
