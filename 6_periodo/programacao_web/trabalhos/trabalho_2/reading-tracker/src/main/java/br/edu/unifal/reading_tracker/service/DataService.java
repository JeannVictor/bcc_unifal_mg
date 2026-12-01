package br.edu.unifal.reading_tracker.service;

import br.edu.unifal.reading_tracker.dto.request.AuthorRequest;
import br.edu.unifal.reading_tracker.dto.request.BookRequest;
import br.edu.unifal.reading_tracker.dto.request.ReadingRequest;
import br.edu.unifal.reading_tracker.dto.request.ThemeRequest;
import br.edu.unifal.reading_tracker.dto.response.ErrorResponse.FieldErrorResponse;
import br.edu.unifal.reading_tracker.dto.response.ImportResponse;
import br.edu.unifal.reading_tracker.entity.*;
import br.edu.unifal.reading_tracker.exception.ConflictException;
import br.edu.unifal.reading_tracker.exception.NotFoundException;
import br.edu.unifal.reading_tracker.exception.ValidationException;
import br.edu.unifal.reading_tracker.repository.*;
import br.edu.unifal.reading_tracker.security.CurrentUserService;
import br.edu.unifal.reading_tracker.seed.SeedData;
import br.edu.unifal.reading_tracker.seed.SeedData.*;
import jakarta.validation.Validator;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.*;
import java.util.function.Function;
import java.util.function.Supplier;
import java.util.stream.Collectors;

// FR-15: export the user's data in the seed.json format and import it back
@Service
@RequiredArgsConstructor
public class DataService {

    private final CountryRepository countryRepository;
    private final ThemeRepository themeRepository;
    private final AuthorRepository authorRepository;
    private final BookRepository bookRepository;
    private final ReadingRepository readingRepository;
    private final CurrentUserService currentUser;
    private final SeedService seedService;
    private final ThemeService themeService;
    private final AuthorService authorService;
    private final BookService bookService;
    private final ReadingService readingService;
    private final Validator validator;

    // ---------- export ----------

    @Transactional(readOnly = true)
    public SeedData exportData() {
        Long ownerId = currentUser.id();
        return new SeedData(
                countryRepository.findAll().stream()
                        .sorted(Comparator.comparing(Country::getId))
                        .map(c -> new CountrySeed(c.getId(), c.getName()))
                        .toList(),
                themeRepository.findAllByOwnerId(ownerId).stream()
                        .sorted(Comparator.comparing(Theme::getId))
                        .map(t -> new ThemeSeed(t.getId(), t.getName()))
                        .toList(),
                authorRepository.findAllByOwnerId(ownerId).stream()
                        .sorted(Comparator.comparing(Author::getId))
                        .map(a -> new AuthorSeed(a.getId(), a.getName(),
                                a.getCountry() != null ? a.getCountry().getId() : null,
                                a.getBirthDate(), a.getDeathDate()))
                        .toList(),
                bookRepository.findAllByOwnerId(ownerId).stream()
                        .sorted(Comparator.comparing(Book::getId))
                        .map(b -> new BookSeed(b.getId(), b.getTitle(),
                                b.getAuthors().stream().map(Author::getId).toList(),
                                b.getPublicationYear(), b.getForm(), b.getMode(), b.getContent(),
                                b.getThemes().stream().map(Theme::getId).toList(),
                                b.getCoverUrl()))   // uploaded images stay in this database only
                        .toList(),
                readingRepository.findAllByBookOwnerId(ownerId).stream()
                        .sorted(Comparator.comparing(Reading::getId))
                        .map(r -> new ReadingSeed(r.getId(), r.getBook().getId(), r.getStatus(), r.getYearRead(),
                                r.getGrade(), r.getRecommendedBy(), r.getPriority(), r.getNotes()))
                        .toList());
    }

    // ---------- import ----------

    // Replaces all data of the user with the file. Every record goes through the same services (and rules)
    // as the CRUD endpoints; any error rolls everything back, so the old data stays untouched.
    @Transactional
    public ImportResponse importData(SeedData data) {
        seedService.clearUserData(currentUser.id());

        Map<Long, Long> countryIds = mapCountries(data.countries());
        Map<Long, Long> themeIds = new HashMap<>();
        Map<Long, Long> authorIds = new HashMap<>();
        Map<Long, Long> bookIds = new HashMap<>();

        List<ThemeSeed> themes = orEmpty(data.themes());
        for (int i = 0; i < themes.size(); i++) {
            ThemeSeed t = themes.get(i);
            ThemeRequest request = new ThemeRequest(t.name());
            Long id = create("themes[" + i + "]", request, () -> themeService.createTheme(request).id());
            remember(themeIds, t.id(), id);
        }

        List<AuthorSeed> authors = orEmpty(data.authors());
        for (int i = 0; i < authors.size(); i++) {
            String path = "authors[" + i + "]";
            AuthorSeed a = authors.get(i);
            Long countryId = a.countryId() == null || countryIds == null
                    ? a.countryId()
                    : resolve(countryIds, a.countryId(), path + ".countryId", "Country");
            AuthorRequest request = new AuthorRequest(a.name(), countryId, a.birthDate(), a.deathDate());
            Long id = create(path, request, () -> authorService.createAuthor(request).id());
            remember(authorIds, a.id(), id);
        }

        List<BookSeed> books = orEmpty(data.books());
        for (int i = 0; i < books.size(); i++) {
            String path = "books[" + i + "]";
            BookSeed b = books.get(i);
            BookRequest request = new BookRequest(b.title(),
                    orEmpty(b.authorIds()).stream().map(id -> resolve(authorIds, id, path + ".authorIds", "Author")).toList(),
                    orEmpty(b.themeIds()).stream().map(id -> resolve(themeIds, id, path + ".themeIds", "Theme")).toList(),
                    b.publicationYear(), b.form(), b.mode(), b.content(), b.coverUrl());
            Long id = create(path, request, () -> bookService.createBook(request).id());
            remember(bookIds, b.id(), id);
        }

        List<ReadingSeed> readings = orEmpty(data.readings());
        for (int i = 0; i < readings.size(); i++) {
            String path = "readings[" + i + "]";
            ReadingSeed r = readings.get(i);
            if (r.bookId() == null) {
                throw new ValidationException(path + ".bookId", "Book is required");
            }
            Long bookId = resolve(bookIds, r.bookId(), path + ".bookId", "Book");
            ReadingRequest request = new ReadingRequest(r.status(), r.yearRead(), r.grade(),
                    r.recommendedBy(), r.priority(), r.notes());
            create(path, request, () -> readingService.createReading(bookId, request).id());
        }

        return new ImportResponse(themes.size(), authors.size(), books.size(), readings.size());
    }

    // file country id -> database country id, matched by name; null when the file has no countries
    private Map<Long, Long> mapCountries(List<CountrySeed> fileCountries) {
        if (fileCountries == null || fileCountries.isEmpty()) {
            return null;   // countryId in the file is already a database id
        }
        Map<String, Long> idsByName = countryRepository.findAll().stream()
                .collect(Collectors.toMap(c -> c.getName().toLowerCase(), Country::getId));
        Map<Long, Long> map = new HashMap<>();
        for (int i = 0; i < fileCountries.size(); i++) {
            CountrySeed c = fileCountries.get(i);
            Long dbId = c.name() == null ? null : idsByName.get(c.name().trim().toLowerCase());
            if (dbId == null) {
                throw new ValidationException("countries[" + i + "].name", "Unknown country: " + c.name());
            }
            map.put(c.id(), dbId);
        }
        return map;
    }

    // Runs the same Bean Validation as the controllers and turns service errors into errors of this record
    private <T> T create(String path, Object request, Supplier<T> action) {
        List<FieldErrorResponse> errors = validator.validate(request).stream()
                .map(v -> new FieldErrorResponse(path + "." + v.getPropertyPath(), v.getMessage()))
                .toList();
        if (!errors.isEmpty()) {
            throw new ValidationException(errors);
        }
        try {
            return action.get();
        } catch (ValidationException ex) {
            throw new ValidationException(ex.getErrors().stream()
                    .map(e -> new FieldErrorResponse(path + "." + e.field(), e.message()))
                    .toList());
        } catch (ConflictException ex) {
            throw new ValidationException(path + ".name", ex.getMessage());
        } catch (NotFoundException ex) {
            throw new ValidationException(path, ex.getMessage());
        }
    }

    private static Long resolve(Map<Long, Long> ids, Long fileId, String field, String entity) {
        Long id = ids.get(fileId);
        if (id == null) {
            throw new ValidationException(field, entity + " " + fileId + " not found in the file");
        }
        return id;
    }

    private static void remember(Map<Long, Long> ids, Long fileId, Long dbId) {
        if (fileId != null) {
            ids.put(fileId, dbId);
        }
    }

    private static <T> List<T> orEmpty(List<T> list) {
        return list != null ? list : List.of();
    }
}
