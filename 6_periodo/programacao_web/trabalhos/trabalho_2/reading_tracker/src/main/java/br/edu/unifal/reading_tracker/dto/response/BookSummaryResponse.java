package br.edu.unifal.reading_tracker.dto.response;

import br.edu.unifal.reading_tracker.entity.Author;
import br.edu.unifal.reading_tracker.entity.Book;
import io.swagger.v3.oas.annotations.media.ArraySchema;
import io.swagger.v3.oas.annotations.media.Schema;

import java.util.List;

@Schema(description = "A book with its authors' names, used inside the views")
public record BookSummaryResponse(
        @Schema(example = "58") Long id,
        @Schema(example = "The Brothers Karamazov") String title,
        @Schema(example = "1880", nullable = true) Integer publicationYear,
        @ArraySchema(schema = @Schema(example = "Fyodor Dostoevsky")) List<String> authorNames,
        @Schema(description = "Cover of the book, or null", nullable = true) String coverUrl) {
    public static BookSummaryResponse from(Book book) {
        return new BookSummaryResponse(book.getId(), book.getTitle(), book.getPublicationYear(),
                book.getAuthors().stream().map(Author::getName).toList(), BookResponse.coverUrlOf(book));
    }
}
