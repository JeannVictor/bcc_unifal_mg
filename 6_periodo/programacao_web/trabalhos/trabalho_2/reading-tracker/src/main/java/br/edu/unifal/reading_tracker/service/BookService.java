package br.edu.unifal.reading_tracker.service;

import br.edu.unifal.reading_tracker.dto.request.BookRequest;
import br.edu.unifal.reading_tracker.dto.response.BookResponse;
import br.edu.unifal.reading_tracker.dto.response.ErrorResponse;
import br.edu.unifal.reading_tracker.entity.Author;
import br.edu.unifal.reading_tracker.entity.Book;
import br.edu.unifal.reading_tracker.entity.Theme;
import br.edu.unifal.reading_tracker.exception.NotFoundException;
import br.edu.unifal.reading_tracker.exception.ValidationException;
import br.edu.unifal.reading_tracker.repository.AuthorRepository;
import br.edu.unifal.reading_tracker.repository.BookCoverRepository;
import br.edu.unifal.reading_tracker.repository.BookRepository;
import br.edu.unifal.reading_tracker.repository.ReadingRepository;
import br.edu.unifal.reading_tracker.repository.ThemeRepository;
import br.edu.unifal.reading_tracker.security.CurrentUserService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Year;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class BookService {

    private static final Set<String> FORMS = Set.of(
            "Novel", "Novella", "Short Story", "Short Story Collection",
            "Play", "Essay", "Treatise", "Diary", "Graphic Novel");
    private static final Set<String> MODES = Set.of(
            "Prose", "Drama", "Poetry", "Sequential Art");
    private static final Set<String> CONTENTS = Set.of(
            "Fiction", "Non-fiction");

    private final BookRepository bookRepository;
    private final AuthorRepository authorRepository;
    private final ThemeRepository themeRepository;
    private final ReadingRepository readingRepository;
    private final BookCoverRepository bookCoverRepository;
    private final CurrentUserService currentUser;

    // ---------- read ----------

    @Transactional(readOnly = true)
    public List<BookResponse> findAll() {
        return bookRepository.findAllByOwnerId(currentUser.id()).stream()
                .map(BookResponse::from)
                .toList();
    }

    @Transactional(readOnly = true)
    public BookResponse getBookById(Long id) {
        return bookRepository.findByIdAndOwnerId(id, currentUser.id())
                .map(BookResponse::from)
                .orElseThrow(() -> new NotFoundException("Book not found with id: " + id));
    }

    // ---------- write ----------

    @Transactional
    public BookResponse createBook(BookRequest request) {
        List<ErrorResponse.FieldErrorResponse> errors = new ArrayList<>();

        validateYear(request, errors);
        validateEnums(request, errors);
        validateCoverUrl(request, errors);
        List<Author> authors = loadAuthors(request.authorIds(), errors);
        List<Theme> themes  = loadThemes(request.themeIds(), errors);

        if (!errors.isEmpty()) throw new ValidationException(errors);

        Book book = new Book();
        book.setOwner(currentUser.reference());
        apply(book, request, authors, themes);
        bookRepository.save(book);
        return BookResponse.from(book);
    }

    @Transactional
    public BookResponse updateBook(Long id, BookRequest request) {
        Book book = bookRepository.findByIdAndOwnerId(id, currentUser.id())
                .orElseThrow(() -> new NotFoundException("Book not found with id: " + id));

        List<ErrorResponse.FieldErrorResponse> errors = new ArrayList<>();

        validateYear(request, errors);
        validateEnums(request, errors);
        validateCoverUrl(request, errors);
        List<Author> authors = loadAuthors(request.authorIds(), errors);
        List<Theme> themes  = loadThemes(request.themeIds(), errors);

        if (!errors.isEmpty()) throw new ValidationException(errors);

        apply(book, request, authors, themes);
        bookRepository.save(book);
        return BookResponse.from(book);
    }

    @Transactional
    public void deleteBook(Long id) {
        Book book = bookRepository.findByIdAndOwnerId(id, currentUser.id())
                .orElseThrow(() -> new NotFoundException("Book not found with id: " + id));
        readingRepository.deleteByBookId(id);
        bookCoverRepository.findById(id).ifPresent(bookCoverRepository::delete);
        bookRepository.delete(book);
    }

    // ---------- validation ----------

    private void validateYear(BookRequest request, List<ErrorResponse.FieldErrorResponse> errors) {
        Integer year = request.publicationYear();
        if (year == null) return;

        if (year == 0) {
            errors.add(new ErrorResponse.FieldErrorResponse(
                    "publicationYear", "Publication year cannot be 0"));
            return;
        }
        if (year > Year.now().getValue()) {
            errors.add(new ErrorResponse.FieldErrorResponse(
                    "publicationYear", "Publication year cannot be in the future"));
        }
    }

    private void validateCoverUrl(BookRequest request, List<ErrorResponse.FieldErrorResponse> errors) {
        String url = request.coverUrl();
        if (url != null && !url.isBlank() && !url.trim().matches("(?i)^https?://\\S+$")) {
            errors.add(new ErrorResponse.FieldErrorResponse(
                    "coverUrl", "Cover URL must start with http:// or https://"));
        }
    }

    private void validateEnums(BookRequest request, List<ErrorResponse.FieldErrorResponse> errors) {
        if (request.form() != null && !FORMS.contains(request.form())) {
            errors.add(new ErrorResponse.FieldErrorResponse(
                    "form", "Invalid form: " + request.form()));
        }
        if (request.mode() != null && !MODES.contains(request.mode())) {
            errors.add(new ErrorResponse.FieldErrorResponse(
                    "mode", "Invalid mode: " + request.mode()));
        }
        if (request.content() != null && !CONTENTS.contains(request.content())) {
            errors.add(new ErrorResponse.FieldErrorResponse(
                    "content", "Invalid content: " + request.content()));
        }
    }

    private List<Author> loadAuthors(List<Long> authorIds,
                                     List<ErrorResponse.FieldErrorResponse> errors) {
        if (authorIds == null || authorIds.isEmpty()) return List.of();

        Set<Long> distinct = new LinkedHashSet<>(authorIds);
        List<Author> found = authorRepository.findAllByIdInAndOwnerId(distinct, currentUser.id());

        if (found.size() != distinct.size()) {
            Set<Long> foundIds = found.stream().map(Author::getId).collect(Collectors.toSet());
            List<Long> missing = distinct.stream()
                    .filter(aid -> !foundIds.contains(aid))
                    .toList();
            errors.add(new ErrorResponse.FieldErrorResponse(
                    "authorIds", "Author ids not found: " + missing));
        }
        return found;
    }

    private List<Theme> loadThemes(List<Long> themeIds,
                                   List<ErrorResponse.FieldErrorResponse> errors) {
        if (themeIds == null || themeIds.isEmpty()) return List.of();

        Set<Long> distinct = new LinkedHashSet<>(themeIds);
        List<Theme> found = themeRepository.findAllByIdInAndOwnerId(distinct, currentUser.id());

        if (found.size() != distinct.size()) {
            Set<Long> foundIds = found.stream().map(Theme::getId).collect(Collectors.toSet());
            List<Long> missing = distinct.stream()
                    .filter(tid -> !foundIds.contains(tid))
                    .toList();
            errors.add(new ErrorResponse.FieldErrorResponse(
                    "themeIds", "Theme ids not found: " + missing));
        }
        return found;
    }

    // ---------- mapper ----------

    private void apply(Book book, BookRequest request,
                       List<Author> authors, List<Theme> themes) {
        book.setTitle(request.title().trim());
        book.setPublicationYear(request.publicationYear());
        book.setForm(request.form());
        book.setMode(request.mode());
        book.setContent(request.content());
        book.setAuthors(new ArrayList<>(authors));
        book.setThemes(new ArrayList<>(themes));

        // a new external URL replaces an uploaded cover; an empty one keeps the uploaded image
        String url = request.coverUrl() == null || request.coverUrl().isBlank() ? null : request.coverUrl().trim();
        if (url != null && book.getCoverVersion() != null) {
            bookCoverRepository.findById(book.getId()).ifPresent(bookCoverRepository::delete);
            book.setCoverVersion(null);
        }
        book.setCoverUrl(url);
    }
}