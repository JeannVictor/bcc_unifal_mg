package br.edu.unifal.reading_tracker.dto.response;

import br.edu.unifal.reading_tracker.entity.Author;
import br.edu.unifal.reading_tracker.entity.Book;
import br.edu.unifal.reading_tracker.entity.Theme;
import io.swagger.v3.oas.annotations.media.ArraySchema;
import io.swagger.v3.oas.annotations.media.Schema;

import java.util.List;

@Schema(description = "A book")
public record BookResponse(
        @Schema(example = "1") Long id,
        @Schema(example = "Crime and Punishment") String title,
        @ArraySchema(schema = @Schema(example = "1")) List<Long> authorIds,
        @Schema(description = "Negative means BC", example = "1866", nullable = true) Integer publicationYear,
        @Schema(example = "Novel", nullable = true) String form,
        @Schema(example = "Prose", nullable = true) String mode,
        @Schema(example = "Fiction", nullable = true) String content,
        @ArraySchema(schema = @Schema(example = "1")) List<Long> themeIds
) {
    public static BookResponse from(Book book) {
        return new BookResponse(
                book.getId(),
                book.getTitle(),
                book.getAuthors().stream().map(Author::getId).toList(),
                book.getPublicationYear(),
                book.getForm(),
                book.getMode(),
                book.getContent(),
                book.getThemes().stream().map(Theme::getId).toList()
        );
    }
}
