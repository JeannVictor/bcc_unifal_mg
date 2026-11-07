package br.edu.unifal.reading_tracker.controller;

import br.edu.unifal.reading_tracker.dto.request.BookRequest;
import br.edu.unifal.reading_tracker.dto.response.BookResponse;
import br.edu.unifal.reading_tracker.service.BookService;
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
@RequestMapping("/api/books")
@RequiredArgsConstructor
@Tag(name = "Books")
public class BookController {

    private final BookService bookService;

    @GetMapping
    @Operation(summary = "List books", description = "Returns every book.")
    @ApiResponse(responseCode = "200", description = "List of books")
    public List<BookResponse> findAll() {
        return bookService.findAll();
    }

    @GetMapping("/{id}")
    @Operation(summary = "Get a book")
    @ApiResponse(responseCode = "200", description = "The book")
    @ApiResponse(responseCode = "404", ref = NOT_FOUND)
    public BookResponse getById(@Parameter(description = "Book id", example = "1") @PathVariable Long id) {
        return bookService.getBookById(id);
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    @Operation(summary = "Create a book",
            description = "Only the title is required, so a book can be saved with its title and completed later. "
                    + "`authorIds` and `themeIds` must reference existing records. "
                    + "The publication year cannot be 0 or in the future; negative values mean BC.")
    @ApiResponse(responseCode = "201", description = "Book created")
    @ApiResponse(responseCode = "400", ref = BAD_REQUEST)
    public BookResponse create(@Valid @RequestBody BookRequest request) {
        return bookService.createBook(request);
    }

    @PutMapping("/{id}")
    @ResponseStatus(HttpStatus.OK)
    @Operation(summary = "Update a book",
            description = "Replaces every field of the book, including its authors and themes. Same rules as create.")
    @ApiResponse(responseCode = "200", description = "Book updated")
    @ApiResponse(responseCode = "400", ref = BAD_REQUEST)
    @ApiResponse(responseCode = "404", ref = NOT_FOUND)
    public BookResponse update(@Parameter(description = "Book id", example = "1") @PathVariable Long id,
                               @Valid @RequestBody BookRequest request) {
        return bookService.updateBook(id, request);
    }

    @DeleteMapping("/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    @Operation(summary = "Delete a book", description = "Also deletes every reading of the book.")
    @ApiResponse(responseCode = "204", description = "Book and its readings deleted")
    @ApiResponse(responseCode = "404", ref = NOT_FOUND)
    public void delete(@Parameter(description = "Book id", example = "1") @PathVariable Long id) {
        bookService.deleteBook(id);
    }
}
