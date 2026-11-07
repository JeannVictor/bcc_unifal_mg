package br.edu.unifal.reading_tracker.dto.request;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;

@Schema(description = "Data to create a theme")
public record ThemeRequest(
        @Schema(description = "Unique name, ignoring upper/lower case", example = "Guilt",
                requiredMode = Schema.RequiredMode.REQUIRED)
        @NotBlank (message = "Name is required") String name) {

}
