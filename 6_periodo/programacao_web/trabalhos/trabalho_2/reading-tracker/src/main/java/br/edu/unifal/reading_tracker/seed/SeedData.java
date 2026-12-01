package br.edu.unifal.reading_tracker.seed;

import java.time.LocalDate;
import java.util.List;

public record SeedData(
        List<CountrySeed> countries,
        List<ThemeSeed> themes,
        List<AuthorSeed> authors,
        List<BookSeed> books,
        List<ReadingSeed> readings
) {
    public record CountrySeed(Long id, String name) {}

    public record ThemeSeed(Long id, String name) {}

    public record AuthorSeed(
            Long id, String name, Long countryId,
            LocalDate birthDate, LocalDate deathDate
    ) {}

    public record BookSeed(
            Long id, String title, List<Long> authorIds,
            Integer publicationYear, String form, String mode,
            String content, List<Long> themeIds,
            String coverUrl            // optional: not in the instructor's seed.json, kept by export/import
    ) {}

    public record ReadingSeed(
            Long id, Long bookId, String status, Integer yearRead,
            Double grade, String recommendedBy, String priority, String notes
    ) {}
}