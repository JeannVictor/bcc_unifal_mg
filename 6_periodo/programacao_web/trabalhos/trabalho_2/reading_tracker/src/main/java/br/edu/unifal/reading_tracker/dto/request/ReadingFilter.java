package br.edu.unifal.reading_tracker.dto.request;

import io.swagger.v3.oas.annotations.Parameter;

// Optional query parameters of GET /api/readings (FR-08); every filter that is present must match
public record ReadingFilter(
        @Parameter(description = "Exact status", example = "Read")
        String status,

        @Parameter(description = "Year read", example = "2021")
        Integer yearRead,

        @Parameter(description = "Id of one of the book's authors", example = "4")
        Long authorId,

        @Parameter(description = "Form of the book", example = "Novel")
        String form,

        @Parameter(description = "Id of one of the book's themes", example = "10")
        Long themeId,

        @Parameter(description = "Search in the book title or an author name (partial, case-insensitive)", example = "dosto")
        String q
) {}
