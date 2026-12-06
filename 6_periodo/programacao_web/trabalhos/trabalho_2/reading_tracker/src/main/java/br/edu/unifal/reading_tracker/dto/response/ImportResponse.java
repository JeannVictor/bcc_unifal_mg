package br.edu.unifal.reading_tracker.dto.response;

import io.swagger.v3.oas.annotations.media.Schema;

@Schema(description = "How many records were imported")
public record ImportResponse(
        @Schema(example = "135") int themes,
        @Schema(example = "101") int authors,
        @Schema(example = "143") int books,
        @Schema(example = "143") int readings) {
}
