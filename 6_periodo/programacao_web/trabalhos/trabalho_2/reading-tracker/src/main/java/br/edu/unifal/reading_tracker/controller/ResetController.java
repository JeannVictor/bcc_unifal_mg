package br.edu.unifal.reading_tracker.controller;

import br.edu.unifal.reading_tracker.service.SeedService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/reset")
@RequiredArgsConstructor
@Tag(name = "Data")
public class ResetController {

    private final SeedService seedService;

    @PostMapping
    @ResponseStatus(HttpStatus.NO_CONTENT)
    @Operation(summary = "Reset data",
            description = "Deletes the logged-in user's authors, books, themes and readings and loads `seed.json` "
                    + "again into that account, in a single transaction. Other users are not affected. "
                    + "The records come back with **new IDs**, because the database never reuses them.")
    @ApiResponse(responseCode = "204", description = "Data restored from the seed")
    public void reset() {
        seedService.reset();
    }
}
