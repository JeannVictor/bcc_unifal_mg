package br.edu.unifal.reading_tracker.dto.request;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;

import java.time.LocalDate;

@Schema(description = "Data to create or update an author")
public record AuthorRequest(
        @Schema(description = "Unique name, ignoring upper/lower case", example = "Fyodor Dostoevsky",
                requiredMode = Schema.RequiredMode.REQUIRED)
        @NotBlank(message = "Name is required") String name,

        @Schema(description = "Nationality: id from GET /api/countries", example = "1", nullable = true)
        Long countryId,

        @Schema(description = "Cannot be in the future", example = "1821-11-11", nullable = true)
        LocalDate birthDate,

        @Schema(description = "Must be after the birth date", example = "1881-02-09", nullable = true)
        LocalDate deathDate
) {}
