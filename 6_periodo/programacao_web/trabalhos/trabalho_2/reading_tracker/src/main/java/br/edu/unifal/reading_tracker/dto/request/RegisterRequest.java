package br.edu.unifal.reading_tracker.dto.request;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

@Schema(description = "Data to create an account")
public record RegisterRequest(
        @Schema(description = "3 to 30 letters, digits, dots, hyphens or underscores; unique, ignoring upper/lower case",
                example = "ana", requiredMode = Schema.RequiredMode.REQUIRED)
        @NotBlank(message = "Username is required")
        @Size(min = 3, max = 30, message = "Username must have 3 to 30 characters")
        @Pattern(regexp = "^[A-Za-z0-9._-]*$", message = "Username may only contain letters, digits, '.', '-' and '_'")
        String username,

        @Schema(description = "8 to 72 characters", example = "reading123", requiredMode = Schema.RequiredMode.REQUIRED)
        @NotBlank(message = "Password is required")
        @Size(min = 8, max = 72, message = "Password must have 8 to 72 characters")
        String password
) {}
