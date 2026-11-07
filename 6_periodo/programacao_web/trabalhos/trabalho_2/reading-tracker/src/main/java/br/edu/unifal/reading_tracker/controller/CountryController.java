package br.edu.unifal.reading_tracker.controller;

import br.edu.unifal.reading_tracker.dto.response.CountryResponse;
import br.edu.unifal.reading_tracker.service.CountryService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/countries")
@RequiredArgsConstructor
@Tag(name = "Countries")
public class CountryController {

    private final CountryService countryService;

    @GetMapping
    @Operation(summary = "List countries",
            description = "Fixed list loaded from the seed data. Countries cannot be created, edited or deleted.")
    @ApiResponse(responseCode = "200", description = "List of countries")
    public List<CountryResponse> findAll() {
        return countryService.findAll();
    }
}
