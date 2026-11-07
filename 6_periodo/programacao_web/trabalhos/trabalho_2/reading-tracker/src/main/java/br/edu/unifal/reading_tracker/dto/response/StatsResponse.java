package br.edu.unifal.reading_tracker.dto.response;

import io.swagger.v3.oas.annotations.media.ArraySchema;
import io.swagger.v3.oas.annotations.media.Schema;

import java.util.List;

@Schema(description = "Reading statistics (FR-12). Averages count only graded readings.")
public record StatsResponse(
        @ArraySchema(arraySchema = @Schema(description = "Readings with status Read per year read, oldest first"))
        List<YearCount> booksReadPerYear,
        @ArraySchema(arraySchema = @Schema(description = "Average grade per year read, oldest first"))
        List<YearAverage> averageGradePerYear,
        @ArraySchema(arraySchema = @Schema(description = "Average grade by the nationality of the book's authors; "
                + "books without authors are left out"))
        List<GroupAverage> averageGradeByNationality,
        @ArraySchema(arraySchema = @Schema(description = "Average grade by form of the book"))
        List<GroupAverage> averageGradeByForm,
        @ArraySchema(arraySchema = @Schema(description = "The 10 books with the highest average grade"))
        List<TopBook> topBooks) {

    public record YearCount(@Schema(example = "2021") int year, @Schema(example = "12") long count) {
    }

    public record YearAverage(@Schema(example = "2021") int year,
                              @Schema(example = "8.25") double average,
                              @Schema(description = "Graded readings in the average", example = "10") long readings) {
    }

    public record GroupAverage(@Schema(example = "Russia") String name,
                               @Schema(example = "8.5") double average,
                               @Schema(description = "Graded readings in the average", example = "6") long readings) {
    }

    public record TopBook(@Schema(example = "58") Long bookId,
                          @Schema(example = "The Brothers Karamazov") String title,
                          @ArraySchema(schema = @Schema(example = "Fyodor Dostoevsky")) List<String> authorNames,
                          @Schema(example = "9.5") double averageGrade,
                          @Schema(description = "Graded readings in the average", example = "1") long readings) {
    }
}
