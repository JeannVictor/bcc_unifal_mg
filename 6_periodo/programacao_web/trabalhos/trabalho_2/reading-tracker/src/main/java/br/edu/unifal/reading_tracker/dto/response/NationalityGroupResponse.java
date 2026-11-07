package br.edu.unifal.reading_tracker.dto.response;

import io.swagger.v3.oas.annotations.media.ArraySchema;
import io.swagger.v3.oas.annotations.media.Schema;

import java.time.LocalDate;
import java.util.List;

@Schema(description = "Authors of one country (FR-11)")
public record NationalityGroupResponse(
        @Schema(description = "Null for the Unknown group", example = "1", nullable = true) Long countryId,
        @Schema(example = "Russia") String country,
        List<AuthorProfile> authors) {

    @Schema(description = "An author with age and books read")
    public record AuthorProfile(
            @Schema(example = "4") Long id,
            @Schema(example = "Fyodor Dostoevsky") String name,
            @Schema(example = "1821-11-11", nullable = true) LocalDate birthDate,
            @Schema(example = "1881-02-09", nullable = true) LocalDate deathDate,
            @Schema(description = "Age at death, or current age if alive; null without a birth date",
                    example = "59", nullable = true) Integer age,
            @ArraySchema(arraySchema = @Schema(description = "Books with at least one reading with status Read"))
            List<BookSummaryResponse> booksRead) {
    }
}
