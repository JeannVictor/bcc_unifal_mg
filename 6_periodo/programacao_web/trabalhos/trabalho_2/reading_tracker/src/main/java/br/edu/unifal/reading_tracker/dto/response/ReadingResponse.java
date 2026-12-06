package br.edu.unifal.reading_tracker.dto.response;


import br.edu.unifal.reading_tracker.entity.Author;
import br.edu.unifal.reading_tracker.entity.Reading;
import io.swagger.v3.oas.annotations.media.ArraySchema;
import io.swagger.v3.oas.annotations.media.Schema;

import java.util.List;

@Schema(description = "A reading of a book, with the book's title and authors for the reading log")
public record ReadingResponse(
        @Schema(example = "1") Long id,
        @Schema(example = "1") Long bookId,
        @Schema(example = "Crime and Punishment") String bookTitle,
        @ArraySchema(schema = @Schema(example = "Fyodor Dostoevsky")) List<String> authorNames,
        @Schema(example = "Read") String status,
        @Schema(example = "2021", nullable = true) Integer yearRead,
        @Schema(example = "8.5", nullable = true) Double grade,
        @Schema(example = "Maria", nullable = true) String recommendedBy,
        @Schema(example = "High", nullable = true) String priority,
        @Schema(example = "Re-read the epilogue.", nullable = true) String notes,
        @Schema(description = "Cover of the book, or null", example = "https://covers.openlibrary.org/b/id/8231856-M.jpg", nullable = true)
        String coverUrl
) {
    public static ReadingResponse from(Reading reading) {
        return new ReadingResponse(
                reading.getId(),
                reading.getBook().getId(),
                reading.getBook().getTitle(),
                reading.getBook().getAuthors().stream().map(Author::getName).toList(),
                reading.getStatus(),
                reading.getYearRead(),
                reading.getGrade(),
                reading.getRecommendedBy(),
                reading.getPriority(),
                reading.getNotes(),
                BookResponse.coverUrlOf(reading.getBook())
        );
    }
}
