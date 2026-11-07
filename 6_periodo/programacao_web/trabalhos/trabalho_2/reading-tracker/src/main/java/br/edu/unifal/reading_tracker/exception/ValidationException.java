package br.edu.unifal.reading_tracker.exception;

import br.edu.unifal.reading_tracker.dto.response.ErrorResponse;

import java.util.List;

public class ValidationException extends RuntimeException {

    private final List<ErrorResponse.FieldErrorResponse> errors;

    public ValidationException(String field, String message) {
        super("Validation failed");
        this.errors = List.of(new ErrorResponse.FieldErrorResponse(field, message));
    }

    public ValidationException(List<ErrorResponse.FieldErrorResponse> errors) {
        super("Validation failed");
        this.errors = errors;
    }

    public List<ErrorResponse.FieldErrorResponse> getErrors() {
        return errors;
    }
}