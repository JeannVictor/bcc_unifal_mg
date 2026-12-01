package br.edu.unifal.reading_tracker.config;

import br.edu.unifal.reading_tracker.repository.AppUserRepository;
import br.edu.unifal.reading_tracker.service.AuthService;
import br.edu.unifal.reading_tracker.service.SeedService;
import lombok.RequiredArgsConstructor;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
@RequiredArgsConstructor
public class SeedLoader implements CommandLineRunner {

    // Demo account created on the first run, so the application can be tried right away
    public static final String DEMO_USERNAME = "demo";
    public static final String DEMO_PASSWORD = "demo1234";

    private final SeedService seedService;
    private final AuthService authService;
    private final AppUserRepository appUserRepository;

    @Override
    public void run(String... args) {
        if (!seedService.hasCountries()) {
            seedService.loadCountries();
        }
        if (appUserRepository.count() == 0) {
            authService.createUser(DEMO_USERNAME, DEMO_PASSWORD);   // also loads the seed data for it
        }
        seedService.backfillSeedCovers();
    }
}
