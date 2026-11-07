package br.edu.unifal.reading_tracker.controller;

import br.edu.unifal.reading_tracker.dto.request.ReadingFilter;
import br.edu.unifal.reading_tracker.dto.request.ReadingRequest;
import br.edu.unifal.reading_tracker.dto.response.ReadingResponse;
import br.edu.unifal.reading_tracker.service.ReadingService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.media.Content;
import io.swagger.v3.oas.annotations.media.ExampleObject;
import io.swagger.v3.oas.annotations.media.Schema;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springdoc.core.annotations.ParameterObject;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

import java.util.List;

import static br.edu.unifal.reading_tracker.config.OpenApiConfig.*;

@RestController
@RequestMapping("/api")
@RequiredArgsConstructor
@Tag(name = "Readings")
public class ReadingController {

    private static final String RULES = """
            Rules that depend on the status:

            | Field | Want to read | Reading | Paused | Read | Abandoned |
            |---|---|---|---|---|---|
            | `yearRead` | empty | empty | empty | **required** | optional |
            | `grade` | empty | empty | empty | optional | optional |
            | `priority` | optional | empty | empty | empty | empty |

            `yearRead` cannot be in the future or before the book's publication year. \
            `grade` goes from 0.0 to 10.0 in steps of 0.5.
            """;

    private static final String EXAMPLE_READ = """
            { "status": "Read", "yearRead": 2021, "grade": 8.5, "recommendedBy": "Maria", "priority": null, "notes": "Re-read the epilogue." }
            """;
    private static final String EXAMPLE_WANT_TO_READ = """
            { "status": "Want to read", "yearRead": null, "grade": null, "recommendedBy": "Maria", "priority": "High", "notes": null }
            """;
    private static final String EXAMPLE_ABANDONED = """
            { "status": "Abandoned", "yearRead": null, "grade": 4.0, "recommendedBy": null, "priority": null, "notes": "Stopped at chapter 3." }
            """;

    private final ReadingService readingService;

    @GetMapping("/readings")
    @Operation(summary = "List readings (reading log)",
            description = "Every reading of every book of the user. All query parameters are optional and can be "
                    + "combined; a reading is returned only when it matches every filter sent (FR-08).")
    @ApiResponse(responseCode = "200", description = "List of readings")
    public List<ReadingResponse> findAll(@ParameterObject ReadingFilter filter) {
        return readingService.findAll(filter);
    }

    @GetMapping("/readings/wishlist")
    @Operation(summary = "Wishlist",
            description = "Readings with status *Want to read*, sorted by priority (High, Medium, Low, none) "
                    + "and then by title. Each item shows who recommended the book (FR-09).")
    @ApiResponse(responseCode = "200", description = "Wishlist")
    public List<ReadingResponse> wishlist() {
        return readingService.wishlist();
    }

    @GetMapping("/books/{bookId}/readings")
    @Operation(summary = "List the readings of a book")
    @ApiResponse(responseCode = "200", description = "Readings of the book (may be empty)")
    @ApiResponse(responseCode = "404", ref = NOT_FOUND)
    public List<ReadingResponse> findByBook(@Parameter(description = "Book id", example = "1") @PathVariable Long bookId) {
        return readingService.findByBook(bookId);
    }

    @PostMapping("/books/{bookId}/readings")
    @ResponseStatus(HttpStatus.CREATED)
    @Operation(summary = "Add a reading to a book", description = RULES, requestBody = @io.swagger.v3.oas.annotations.parameters.RequestBody(content = @Content(
            schema = @Schema(implementation = ReadingRequest.class),
            examples = {
                    @ExampleObject(name = "Read", value = EXAMPLE_READ),
                    @ExampleObject(name = "Want to read (wishlist)", value = EXAMPLE_WANT_TO_READ),
                    @ExampleObject(name = "Abandoned", value = EXAMPLE_ABANDONED)})))
    @ApiResponse(responseCode = "201", description = "Reading created")
    @ApiResponse(responseCode = "400", ref = BAD_REQUEST)
    @ApiResponse(responseCode = "404", ref = NOT_FOUND)
    public ReadingResponse create(@Parameter(description = "Book id", example = "1") @PathVariable Long bookId,
                                  @Valid @RequestBody ReadingRequest request) {
        return readingService.createReading(bookId, request);
    }

    @PutMapping("/readings/{id}")
    @ResponseStatus(HttpStatus.OK)
    @Operation(summary = "Update a reading",
            description = "Replaces every field of the reading; the book cannot be changed.\n\n" + RULES,
            requestBody = @io.swagger.v3.oas.annotations.parameters.RequestBody(content = @Content(
                    schema = @Schema(implementation = ReadingRequest.class),
                    examples = {
                            @ExampleObject(name = "Read", value = EXAMPLE_READ),
                            @ExampleObject(name = "Want to read (wishlist)", value = EXAMPLE_WANT_TO_READ),
                            @ExampleObject(name = "Abandoned", value = EXAMPLE_ABANDONED)})))
    @ApiResponse(responseCode = "200", description = "Reading updated")
    @ApiResponse(responseCode = "400", ref = BAD_REQUEST)
    @ApiResponse(responseCode = "404", ref = NOT_FOUND)
    public ReadingResponse update(@Parameter(description = "Reading id", example = "1") @PathVariable Long id,
                                  @Valid @RequestBody ReadingRequest request) {
        return readingService.updateReading(id, request);
    }

    @DeleteMapping("/readings/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    @Operation(summary = "Delete a reading")
    @ApiResponse(responseCode = "204", description = "Reading deleted")
    @ApiResponse(responseCode = "404", ref = NOT_FOUND)
    public void delete(@Parameter(description = "Reading id", example = "1") @PathVariable Long id) {
        readingService.deleteReading(id);
    }
}
