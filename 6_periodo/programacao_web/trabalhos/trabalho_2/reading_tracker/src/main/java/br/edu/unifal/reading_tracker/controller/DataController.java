package br.edu.unifal.reading_tracker.controller;

import br.edu.unifal.reading_tracker.dto.response.ImportResponse;
import br.edu.unifal.reading_tracker.seed.SeedData;
import br.edu.unifal.reading_tracker.service.DataService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ContentDisposition;
import org.springframework.http.HttpHeaders;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;

import static br.edu.unifal.reading_tracker.config.OpenApiConfig.BAD_REQUEST;

@RestController
@RequestMapping("/api")
@RequiredArgsConstructor
@Tag(name = "Data")
public class DataController {

    private final DataService dataService;

    @GetMapping("/export")
    @Operation(summary = "Export data",
            description = "Downloads every theme, author, book and reading of the user, plus the country list, "
                    + "as JSON in the same format as `seed.json` (FR-15).")
    @ApiResponse(responseCode = "200", description = "JSON file (`reading-tracker-YYYY-MM-DD.json`)")
    public ResponseEntity<SeedData> exportData() {
        String filename = "reading-tracker-" + LocalDate.now() + ".json";
        return ResponseEntity.ok()
                .header(HttpHeaders.CONTENT_DISPOSITION, ContentDisposition.attachment().filename(filename).build().toString())
                .body(dataService.exportData());
    }

    @PostMapping("/import")
    @Operation(summary = "Import data",
            description = "**Replaces** all data of the user with the JSON sent (the format of `GET /api/export` "
                    + "and of `seed.json`). IDs in the file only link the records to each other; the database "
                    + "creates new ones. Countries are matched by name. Every record is checked with the same rules "
                    + "as the other endpoints; on any error nothing is changed and `400` lists the invalid fields, "
                    + "e.g. `books[3].publicationYear` (FR-15).")
    @ApiResponse(responseCode = "200", description = "Data imported")
    @ApiResponse(responseCode = "400", ref = BAD_REQUEST)
    public ImportResponse importData(@RequestBody SeedData data) {
        return dataService.importData(data);
    }
}
