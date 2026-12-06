package br.edu.unifal.reading_tracker.controller;

import br.edu.unifal.reading_tracker.dto.response.CenturyGroupResponse;
import br.edu.unifal.reading_tracker.dto.response.NationalityGroupResponse;
import br.edu.unifal.reading_tracker.dto.response.StatsResponse;
import br.edu.unifal.reading_tracker.service.ReportService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api")
@RequiredArgsConstructor
@Tag(name = "Views")
public class ReportController {

    private final ReportService reportService;

    @GetMapping("/books/by-century")
    @Operation(summary = "Books by century",
            description = "Books grouped by the century of original publication, in chronological order "
                    + "(e.g. 5th century BC, 17th century, 20th century) and sorted by year inside each group. "
                    + "Books without a publication year are in the last group, *Unknown century* (FR-10).")
    @ApiResponse(responseCode = "200", description = "Groups of books")
    public List<CenturyGroupResponse> booksByCentury() {
        return reportService.booksByCentury();
    }

    @GetMapping("/authors/by-nationality")
    @Operation(summary = "Authors by nationality",
            description = "Authors grouped by country (authors without a nationality are in the last group, *Unknown*), "
                    + "each with birth and death dates, age (at death, or current age if alive) and the books "
                    + "with at least one reading with status Read (FR-11).")
    @ApiResponse(responseCode = "200", description = "Groups of authors")
    public List<NationalityGroupResponse> authorsByNationality() {
        return reportService.authorsByNationality();
    }

    @GetMapping("/stats")
    @Operation(summary = "Statistics",
            description = "Books read per year, average grade per year, by author nationality and by form, "
                    + "and the top 10 books by average grade (FR-12). Averages count only graded readings; "
                    + "books read per year counts only readings with status Read.")
    @ApiResponse(responseCode = "200", description = "Statistics")
    public StatsResponse stats() {
        return reportService.stats();
    }
}
