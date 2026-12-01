package br.edu.unifal.reading_tracker.controller;

import br.edu.unifal.reading_tracker.dto.request.BookRequest;
import br.edu.unifal.reading_tracker.dto.response.BookResponse;
import br.edu.unifal.reading_tracker.service.BookCoverService;
import br.edu.unifal.reading_tracker.service.BookService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.CacheControl;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.bind.annotation.*;

import java.time.Duration;
import java.util.List;

import static br.edu.unifal.reading_tracker.config.OpenApiConfig.*;

@RestController
@RequestMapping("/api/books")
@RequiredArgsConstructor
@Tag(name = "Books")
public class BookController {

    private final BookService bookService;
    private final BookCoverService bookCoverService;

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

    // ---------- cover image ----------

    @PutMapping(path = "/{id}/cover", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    @Operation(summary = "Upload a cover image",
            description = "Stores the image in the database and uses it as the cover (it replaces an external cover URL). "
                    + "JPEG, PNG, WebP or GIF, up to 2 MB. Send the file in the multipart part `file`.")
    @ApiResponse(responseCode = "200", description = "Book with the new cover")
    @ApiResponse(responseCode = "400", ref = BAD_REQUEST)
    @ApiResponse(responseCode = "404", ref = NOT_FOUND)
    public BookResponse uploadCover(@Parameter(description = "Book id", example = "1") @PathVariable Long id,
                                    @RequestPart("file") MultipartFile file) {
        return bookCoverService.upload(id, file);
    }

    @GetMapping("/{id}/cover")
    @Operation(summary = "Get the uploaded cover image",
            description = "Returns the image bytes. The `coverUrl` of a book already points here when it has an uploaded cover.")
    @ApiResponse(responseCode = "200", description = "The image", content = @io.swagger.v3.oas.annotations.media.Content(mediaType = "image/*"))
    @ApiResponse(responseCode = "404", ref = NOT_FOUND)
    public ResponseEntity<byte[]> getCover(@Parameter(description = "Book id", example = "1") @PathVariable Long id) {
        BookCoverService.CoverImage cover = bookCoverService.read(id);
        // the URL carries a version (?v=...), so the image can be cached; "private" because it belongs to one user
        return ResponseEntity.ok()
                .contentType(MediaType.parseMediaType(cover.contentType()))
                .cacheControl(CacheControl.maxAge(Duration.ofDays(30)).cachePrivate())
                .body(cover.data());
    }

    @DeleteMapping("/{id}/cover")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    @Operation(summary = "Remove the cover", description = "Removes the uploaded image and the external cover URL.")
    @ApiResponse(responseCode = "204", description = "Cover removed")
    @ApiResponse(responseCode = "404", ref = NOT_FOUND)
    public void deleteCover(@Parameter(description = "Book id", example = "1") @PathVariable Long id) {
        bookCoverService.delete(id);
    }
}
