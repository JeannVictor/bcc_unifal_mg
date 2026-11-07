package br.edu.unifal.reading_tracker.controller;

import br.edu.unifal.reading_tracker.dto.request.AuthorRequest;

import br.edu.unifal.reading_tracker.dto.response.AuthorResponse;
import br.edu.unifal.reading_tracker.service.AuthorService;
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
@RequestMapping("/api/authors")
@RequiredArgsConstructor
@Tag(name = "Authors")
public class AuthorController {

    private final AuthorService authorService;

    @GetMapping
    @Operation(summary = "List authors", description = "Returns every author.")
    @ApiResponse(responseCode = "200", description = "List of authors")
    public List<AuthorResponse> findAll() {
        return authorService.findAll();
    }

    @GetMapping("/{id}")
    @Operation(summary = "Get an author")
    @ApiResponse(responseCode = "200", description = "The author")
    @ApiResponse(responseCode = "404", ref = NOT_FOUND)
    public AuthorResponse getById(@Parameter(description = "Author id", example = "1") @PathVariable Long id) {
        return authorService.getAuthorById(id);
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    @Operation(summary = "Create an author",
            description = "The name is required and unique (case-insensitive). The birth date cannot be in the future "
                    + "and the death date must be after the birth date. `countryId` must be one of `GET /api/countries`.")
    @ApiResponse(responseCode = "201", description = "Author created")
    @ApiResponse(responseCode = "400", ref = BAD_REQUEST)
    @ApiResponse(responseCode = "409", ref = CONFLICT)
    public AuthorResponse create(@Valid @RequestBody AuthorRequest request) {
        return authorService.createAuthor(request);
    }

    @PutMapping("/{id}")
    @ResponseStatus(HttpStatus.OK)
    @Operation(summary = "Update an author", description = "Replaces every field of the author. Same rules as create.")
    @ApiResponse(responseCode = "200", description = "Author updated")
    @ApiResponse(responseCode = "400", ref = BAD_REQUEST)
    @ApiResponse(responseCode = "404", ref = NOT_FOUND)
    @ApiResponse(responseCode = "409", ref = CONFLICT)
    public AuthorResponse update(@Parameter(description = "Author id", example = "1") @PathVariable Long id,
                                 @Valid @RequestBody AuthorRequest request) {
        return authorService.updateAuthor(id, request);
    }

    @DeleteMapping("/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    @Operation(summary = "Delete an author",
            description = "An author linked to at least one book cannot be deleted; the `409` message names those books.")
    @ApiResponse(responseCode = "204", description = "Author deleted")
    @ApiResponse(responseCode = "404", ref = NOT_FOUND)
    @ApiResponse(responseCode = "409", ref = CONFLICT)
    public void delete(@Parameter(description = "Author id", example = "1") @PathVariable Long id) {
        authorService.deleteAuthor(id);
    }
}
