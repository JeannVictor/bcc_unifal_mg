package br.edu.unifal.reading_tracker.service;

import br.edu.unifal.reading_tracker.dto.request.ReadingFilter;
import br.edu.unifal.reading_tracker.dto.request.ReadingRequest;
import br.edu.unifal.reading_tracker.dto.response.ErrorResponse;
import br.edu.unifal.reading_tracker.dto.response.ReadingResponse;
import br.edu.unifal.reading_tracker.entity.Book;
import br.edu.unifal.reading_tracker.entity.Reading;
import br.edu.unifal.reading_tracker.exception.NotFoundException;
import br.edu.unifal.reading_tracker.exception.ValidationException;
import br.edu.unifal.reading_tracker.repository.BookRepository;
import br.edu.unifal.reading_tracker.repository.ReadingRepository;
import br.edu.unifal.reading_tracker.repository.ReadingSpecifications;
import br.edu.unifal.reading_tracker.security.CurrentUserService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Year;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.Set;

@Service
@RequiredArgsConstructor
public class ReadingService {

    private static final String READ = "Read";
    private static final String ABANDONED = "Abandoned";
    private static final String WANT_TO_READ = "Want to read";
    private static final String READING = "Reading";
    private static final String PAUSED = "Paused";

    private static final Set<String> STATUSES = Set.of(
            WANT_TO_READ, READING, PAUSED, READ, ABANDONED);
    private static final Set<String> PRIORITIES = Set.of("Low", "Medium", "High");

    // Wishlist order: High first, readings without priority last
    private static final Map<String, Integer> PRIORITY_ORDER = Map.of("High", 0, "Medium", 1, "Low", 2);

    private final ReadingRepository readingRepository;
    private final BookRepository bookRepository;
    private final CurrentUserService currentUser;

    // ---------- read ----------

    // Reading log, with the optional filters of FR-08
    @Transactional(readOnly = true)
    public List<ReadingResponse> findAll(ReadingFilter filter) {
        return readingRepository.findAll(ReadingSpecifications.matching(currentUser.id(), filter)).stream()
                .sorted(Comparator.comparing(Reading::getId))
                .map(ReadingResponse::from)
                .toList();
    }

    // FR-09: readings with status Want to read, by priority (High, Medium, Low, none), then by title
    @Transactional(readOnly = true)
    public List<ReadingResponse> wishlist() {
        return readingRepository.findAllByBookOwnerIdAndStatus(currentUser.id(), WANT_TO_READ).stream()
                .sorted(Comparator
                        .comparing(ReadingService::priorityRank)
                        .thenComparing(r -> r.getBook().getTitle(), String.CASE_INSENSITIVE_ORDER))
                .map(ReadingResponse::from)
                .toList();
    }

    // Map.of rejects null keys, so a reading without priority is handled before the lookup
    private static int priorityRank(Reading reading) {
        String priority = reading.getPriority();
        return priority == null ? PRIORITY_ORDER.size() : PRIORITY_ORDER.getOrDefault(priority, PRIORITY_ORDER.size());
    }

    @Transactional(readOnly = true)
    public List<ReadingResponse> findByBook(Long bookId) {
        if (!bookRepository.existsByIdAndOwnerId(bookId, currentUser.id())) {
            throw new NotFoundException("Book not found with id: " + bookId);
        }
        return readingRepository.findByBookId(bookId).stream()
                .map(ReadingResponse::from)
                .toList();
    }

    // ---------- write ----------

    @Transactional
    public ReadingResponse createReading(Long bookId, ReadingRequest request) {
        Book book = bookRepository.findByIdAndOwnerId(bookId, currentUser.id())
                .orElseThrow(() -> new NotFoundException("Book not found with id: " + bookId));

        List<ErrorResponse.FieldErrorResponse> errors = new ArrayList<>();
        validate(request, book, errors);
        if (!errors.isEmpty()) throw new ValidationException(errors);

        Reading reading = new Reading();
        reading.setBook(book);
        apply(reading, request);
        readingRepository.save(reading);
        return ReadingResponse.from(reading);
    }

    @Transactional
    public ReadingResponse updateReading(Long id, ReadingRequest request) {
        Reading reading = readingRepository.findByIdAndBookOwnerId(id, currentUser.id())
                .orElseThrow(() -> new NotFoundException("Reading not found with id: " + id));

        List<ErrorResponse.FieldErrorResponse> errors = new ArrayList<>();
        validate(request, reading.getBook(), errors);
        if (!errors.isEmpty()) throw new ValidationException(errors);

        apply(reading, request);
        readingRepository.save(reading);
        return ReadingResponse.from(reading);
    }

    @Transactional
    public void deleteReading(Long id) {
        Reading reading = readingRepository.findByIdAndBookOwnerId(id, currentUser.id())
                .orElseThrow(() -> new NotFoundException("Reading not found with id: " + id));
        readingRepository.delete(reading);
    }

    // ---------- validation ----------

    private void validate(ReadingRequest request, Book book,
                          List<ErrorResponse.FieldErrorResponse> errors) {
        String status = request.status();

        // 1. valid status?
        if (!STATUSES.contains(status)) {
            errors.add(new ErrorResponse.FieldErrorResponse(
                    "status", "Invalid status: " + status));
            return;  // without a valid status, the other rules make no sense
        }

        // 2. yearRead
        Integer yearRead = request.yearRead();

        if (READ.equals(status) && yearRead == null) {
            errors.add(new ErrorResponse.FieldErrorResponse(
                    "yearRead", "Year read is required when status is Read"));
        } else if (!READ.equals(status) && !ABANDONED.equals(status) && yearRead != null) {
            errors.add(new ErrorResponse.FieldErrorResponse(
                    "yearRead", "Year read is not allowed for status " + status));
        }

        if (yearRead != null) {
            if (yearRead > Year.now().getValue()) {
                errors.add(new ErrorResponse.FieldErrorResponse(
                        "yearRead", "Year read cannot be in the future"));
            }
            Integer pubYear = book.getPublicationYear();
            if (pubYear != null && yearRead < pubYear) {
                errors.add(new ErrorResponse.FieldErrorResponse(
                        "yearRead", "Year read cannot be before publication year (" + pubYear + ")"));
            }
        }

        // 3. grade
        Double grade = request.grade();
        if (grade != null) {
            if (!READ.equals(status) && !ABANDONED.equals(status)) {
                errors.add(new ErrorResponse.FieldErrorResponse(
                        "grade", "Grade is only allowed for Read or Abandoned"));
            } else if (grade < 0.0 || grade > 10.0) {
                errors.add(new ErrorResponse.FieldErrorResponse(
                        "grade", "Grade must be between 0.0 and 10.0"));
            } else if ((grade * 2) % 1 != 0) {
                errors.add(new ErrorResponse.FieldErrorResponse(
                        "grade", "Grade must be in steps of 0.5"));
            }
        }

        // 4. priority
        String priority = request.priority();
        if (priority != null) {
            if (!WANT_TO_READ.equals(status)) {
                errors.add(new ErrorResponse.FieldErrorResponse(
                        "priority", "Priority is only allowed for Want to read"));
            } else if (!PRIORITIES.contains(priority)) {
                errors.add(new ErrorResponse.FieldErrorResponse(
                        "priority", "Invalid priority: " + priority));
            }
        }
    }

    // ---------- mapper ----------

    private void apply(Reading reading, ReadingRequest request) {
        reading.setStatus(request.status());
        reading.setYearRead(request.yearRead());
        reading.setGrade(request.grade());
        reading.setRecommendedBy(trimOrNull(request.recommendedBy()));
        reading.setPriority(request.priority());
        reading.setNotes(request.notes());
    }

    private String trimOrNull(String s) {
        return s == null ? null : s.trim();
    }
}