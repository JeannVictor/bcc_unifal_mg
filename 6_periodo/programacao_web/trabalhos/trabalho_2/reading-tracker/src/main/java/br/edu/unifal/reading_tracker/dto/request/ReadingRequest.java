package br.edu.unifal.reading_tracker.dto.request;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

@Schema(description = "Data to create or update a reading. The book comes from the URL.")
public record ReadingRequest(
        @Schema(description = "Status of the reading", example = "Read", requiredMode = Schema.RequiredMode.REQUIRED,
                allowableValues = {"Want to read", "Reading", "Paused", "Read", "Abandoned"})
        @NotBlank(message = "Status is required") String status,

        @Schema(description = "Required when status is Read; optional when Abandoned; empty otherwise. "
                + "Not in the future and not before the book's publication year", example = "2021", nullable = true)
        Integer yearRead,

        @Schema(description = "Only for Read or Abandoned. From 0.0 to 10.0 in steps of 0.5",
                example = "8.5", minimum = "0", maximum = "10", multipleOf = 0.5, nullable = true)
        Double grade,

        @Schema(description = "Free text, e.g. a friend's name", example = "Maria", nullable = true)
        String recommendedBy,

        @Schema(description = "Only for Want to read", example = "High", nullable = true,
                allowableValues = {"Low", "Medium", "High"})
        String priority,

        @Schema(description = "Long text, up to 4000 characters", example = "Re-read the epilogue.",
                maxLength = 4000, nullable = true)
        @Size(max = 4000, message = "Notes must have at most 4000 characters") String notes
) {}
