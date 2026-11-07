package br.edu.unifal.reading_tracker.dto.response;

import io.swagger.v3.oas.annotations.media.Schema;

import java.util.List;

@Schema(description = "Error body used by every 400, 404 and 409 response")
public record ErrorResponse(
        @Schema(description = "HTTP status code", example = "400") int status,
        @Schema(description = "Summary of the error", example = "Validation failed") String message,
        @Schema(description = "One entry per invalid field (400 only); empty for 404 and 409") List<FieldErrorResponse> errors) {

    @Schema(description = "Validation error of one field")
    public record FieldErrorResponse(
            @Schema(description = "Name of the invalid field", example = "yearRead") String field,
            @Schema(description = "Message to show next to the field", example = "Year read is required when status is Read") String message) {}

    public static ErrorResponse of(int status, String message) {
        return new ErrorResponse(status, message, List.of());
    }

    public static ErrorResponse of(int status, String message, List<FieldErrorResponse> errors) {
        return new ErrorResponse(status, message, errors);
    }
}
