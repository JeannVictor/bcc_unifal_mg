package br.edu.unifal.reading_tracker.dto.response;

import io.swagger.v3.oas.annotations.media.Schema;

import java.util.List;

@Schema(description = "Books of one century (FR-10)")
public record CenturyGroupResponse(
        @Schema(description = "Label of the century", example = "5th century BC") String century,
        @Schema(description = "Century number: negative for BC, null for the Unknown century group",
                example = "-5", nullable = true) Integer centuryNumber,
        @Schema(description = "Books sorted by publication year") List<BookSummaryResponse> books) {
}
