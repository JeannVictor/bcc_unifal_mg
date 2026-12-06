package br.edu.unifal.reading_tracker.dto.response;

import br.edu.unifal.reading_tracker.entity.AppUser;
import io.swagger.v3.oas.annotations.media.Schema;

@Schema(description = "The logged-in user")
public record UserResponse(
        @Schema(example = "1") Long id,
        @Schema(example = "ana") String username) {
    public static UserResponse from(AppUser user) {
        return new UserResponse(user.getId(), user.getUsername());
    }
}
