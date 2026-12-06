package br.edu.unifal.reading_tracker.dto.request;

import io.swagger.v3.oas.annotations.media.ArraySchema;
import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

import java.util.List;

@Schema(description = "Data to create or update a book. Only the title is required.")
public record BookRequest(
        @Schema(description = "Title of the book", example = "Crime and Punishment",
                requiredMode = Schema.RequiredMode.REQUIRED)
        @NotBlank(message = "Title is required") String title,

        @ArraySchema(arraySchema = @Schema(description = "Ids of existing authors (zero or more)"),
                schema = @Schema(example = "1"))
        List<Long> authorIds,

        @ArraySchema(arraySchema = @Schema(description = "Ids of existing themes (zero or more, no duplicates)"),
                schema = @Schema(example = "1"))
        List<Long> themeIds,

        @Schema(description = "Original publication year. Not 0 and not in the future; negative means BC (e.g. -429)",
                example = "1866", nullable = true)
        Integer publicationYear,

        @Schema(description = "Form of the book", example = "Novel", nullable = true, allowableValues = {
                "Novel", "Novella", "Short Story", "Short Story Collection", "Play",
                "Essay", "Treatise", "Diary", "Graphic Novel"})
        String form,

        @Schema(description = "Mode of expression", example = "Prose", nullable = true,
                allowableValues = {"Prose", "Drama", "Poetry", "Sequential Art"})
        String mode,

        @Schema(description = "Content", example = "Fiction", nullable = true,
                allowableValues = {"Fiction", "Non-fiction"})
        String content,

        @Schema(description = "External cover image (http or https). Leave empty to keep an uploaded cover; "
                + "a new URL replaces an uploaded cover.",
                example = "https://covers.openlibrary.org/b/id/8231856-M.jpg", nullable = true)
        @Size(max = 2048, message = "Cover URL must have at most 2048 characters")
        String coverUrl
) {}
