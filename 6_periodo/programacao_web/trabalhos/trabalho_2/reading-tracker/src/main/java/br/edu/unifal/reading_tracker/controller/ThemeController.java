package br.edu.unifal.reading_tracker.controller;


import br.edu.unifal.reading_tracker.dto.request.ThemeRequest;
import br.edu.unifal.reading_tracker.dto.response.ThemeResponse;
import br.edu.unifal.reading_tracker.service.ThemeService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

import java.util.List;

import static br.edu.unifal.reading_tracker.config.OpenApiConfig.*;

@RestController
@RequestMapping("/api/themes")
@RequiredArgsConstructor
@Tag(name = "Themes")
public class ThemeController {

    private final ThemeService themeService;

    @GetMapping
    @Operation(summary = "List themes")
    @ApiResponse(responseCode = "200", description = "List of themes")
    public List<ThemeResponse> findAll() {
        return themeService.findAll();
    }

    @GetMapping("/{id}")
    @Operation(summary = "Get a theme")
    @ApiResponse(responseCode = "200", description = "The theme")
    @ApiResponse(responseCode = "404", ref = NOT_FOUND)
    public ThemeResponse getById(@Parameter(description = "Theme id", example = "1") @PathVariable Long id) {
        return themeService.getById(id);
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    @Operation(summary = "Create a theme",
            description = "Theme names are unique, ignoring upper/lower case. Used by the book form to create a theme on the spot.")
    @ApiResponse(responseCode = "201", description = "Theme created")
    @ApiResponse(responseCode = "400", ref = BAD_REQUEST)
    @ApiResponse(responseCode = "409", ref = CONFLICT)
    public ThemeResponse create(@Valid @RequestBody ThemeRequest request) {
        return themeService.createTheme(request);
    }
}
