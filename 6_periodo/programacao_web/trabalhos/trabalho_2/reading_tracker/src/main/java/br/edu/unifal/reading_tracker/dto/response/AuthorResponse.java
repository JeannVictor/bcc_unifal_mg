package br.edu.unifal.reading_tracker.dto.response;

import br.edu.unifal.reading_tracker.entity.Author;
import io.swagger.v3.oas.annotations.media.Schema;

import java.time.LocalDate;

@Schema(description = "An author")
public record AuthorResponse(
        @Schema(example = "1") Long id,
        @Schema(example = "Fyodor Dostoevsky") String name,
        @Schema(description = "Id of the country, or null when unknown", example = "1", nullable = true) Long countryId,
        @Schema(example = "1821-11-11", nullable = true) LocalDate birthDate,
        @Schema(example = "1881-02-09", nullable = true) LocalDate deathDate) {
    public static AuthorResponse from(Author author) {
        return new AuthorResponse(author.getId(), author.getName(), author.getCountry() != null ? author.getCountry().getId() : null,
                author.getBirthDate(), author.getDeathDate());
    }
}
