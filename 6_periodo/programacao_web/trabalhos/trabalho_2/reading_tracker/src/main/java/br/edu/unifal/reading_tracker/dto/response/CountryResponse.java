package br.edu.unifal.reading_tracker.dto.response;

import br.edu.unifal.reading_tracker.entity.Country;
import io.swagger.v3.oas.annotations.media.Schema;

@Schema(description = "A country, used as an author's nationality")
public record CountryResponse(
        @Schema(example = "1") Long id,
        @Schema(example = "Russia") String name) {
    public static CountryResponse from(Country country) {
        return new CountryResponse(country.getId(), country.getName());
    }
}
