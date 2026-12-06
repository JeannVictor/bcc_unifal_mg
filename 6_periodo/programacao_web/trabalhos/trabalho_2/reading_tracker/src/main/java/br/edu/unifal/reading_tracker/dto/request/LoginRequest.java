package br.edu.unifal.reading_tracker.dto.request;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;

@Schema(description = "Credentials to log in")
public record LoginRequest(
        @Schema(example = "demo", requiredMode = Schema.RequiredMode.REQUIRED)
        @NotBlank(message = "Username is required") String username,

        @Schema(example = "demo1234", requiredMode = Schema.RequiredMode.REQUIRED)
        @NotBlank(message = "Password is required") String password
) {}
