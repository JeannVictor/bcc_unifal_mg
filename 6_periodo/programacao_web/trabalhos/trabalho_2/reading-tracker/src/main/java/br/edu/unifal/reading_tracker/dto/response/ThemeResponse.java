package br.edu.unifal.reading_tracker.dto.response;

import br.edu.unifal.reading_tracker.entity.Theme;
import io.swagger.v3.oas.annotations.media.Schema;

@Schema(description = "A theme tag")
public record ThemeResponse(
        @Schema(example = "1") Long id,
        @Schema(example = "Guilt") String name) {
    public static ThemeResponse from(Theme theme) {
        return new ThemeResponse(theme.getId(), theme.getName());
    }
}
