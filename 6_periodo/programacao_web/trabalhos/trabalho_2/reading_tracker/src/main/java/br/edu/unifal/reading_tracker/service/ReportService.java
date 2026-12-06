package br.edu.unifal.reading_tracker.service;

import br.edu.unifal.reading_tracker.dto.response.BookSummaryResponse;
import br.edu.unifal.reading_tracker.dto.response.CenturyGroupResponse;
import br.edu.unifal.reading_tracker.dto.response.NationalityGroupResponse;
import br.edu.unifal.reading_tracker.dto.response.NationalityGroupResponse.AuthorProfile;
import br.edu.unifal.reading_tracker.dto.response.StatsResponse;
import br.edu.unifal.reading_tracker.dto.response.StatsResponse.GroupAverage;
import br.edu.unifal.reading_tracker.dto.response.StatsResponse.TopBook;
import br.edu.unifal.reading_tracker.dto.response.StatsResponse.YearAverage;
import br.edu.unifal.reading_tracker.dto.response.StatsResponse.YearCount;
import br.edu.unifal.reading_tracker.entity.Author;
import br.edu.unifal.reading_tracker.entity.Book;
import br.edu.unifal.reading_tracker.entity.Country;
import br.edu.unifal.reading_tracker.entity.Reading;
import br.edu.unifal.reading_tracker.repository.AuthorRepository;
import br.edu.unifal.reading_tracker.repository.BookRepository;
import br.edu.unifal.reading_tracker.repository.ReadingRepository;
import br.edu.unifal.reading_tracker.security.CurrentUserService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDate;
import java.time.Period;
import java.util.*;
import java.util.function.Function;
import java.util.stream.Collectors;

// Views computed from the data (FR-10, FR-11, FR-12): never stored, always recalculated
@Service
@RequiredArgsConstructor
public class ReportService {

    private static final String READ = "Read";
    private static final String UNKNOWN = "Unknown";
    private static final int TOP_BOOKS = 10;

    private final BookRepository bookRepository;
    private final AuthorRepository authorRepository;
    private final ReadingRepository readingRepository;
    private final CurrentUserService currentUser;

    // ---------- FR-10: books by century ----------

    @Transactional(readOnly = true)
    public List<CenturyGroupResponse> booksByCentury() {
        Map<Optional<Integer>, List<Book>> byCentury = bookRepository.findAllByOwnerId(currentUser.id()).stream()
                .collect(Collectors.groupingBy(b -> Optional.ofNullable(centuryOf(b.getPublicationYear()))));

        Comparator<Book> byYearThenTitle = Comparator
                .comparing(Book::getPublicationYear, Comparator.nullsLast(Comparator.naturalOrder()))
                .thenComparing(Book::getTitle, String.CASE_INSENSITIVE_ORDER);

        // chronological: 5th century BC, ..., 1st century BC, 1st century, ..., 21st century, Unknown century
        return byCentury.entrySet().stream()
                .sorted(Map.Entry.comparingByKey(Comparator.comparing(
                        (Optional<Integer> key) -> key.orElse(null), Comparator.nullsLast(Comparator.naturalOrder()))))
                .map(entry -> new CenturyGroupResponse(
                        entry.getKey().map(ReportService::centuryLabel).orElse("Unknown century"),
                        entry.getKey().orElse(null),
                        entry.getValue().stream().sorted(byYearThenTitle).map(BookSummaryResponse::from).toList()))
                .toList();
    }

    // 1..100 -> 1, 101..200 -> 2; negative years (BC) give negative centuries; no year 0
    static Integer centuryOf(Integer year) {
        if (year == null || year == 0) {
            return null;
        }
        int century = (Math.abs(year) - 1) / 100 + 1;
        return year > 0 ? century : -century;
    }

    static String centuryLabel(int century) {
        int n = Math.abs(century);
        return ordinal(n) + " century" + (century < 0 ? " BC" : "");
    }

    private static String ordinal(int n) {
        if (n % 100 >= 11 && n % 100 <= 13) {
            return n + "th";
        }
        return n + switch (n % 10) {
            case 1 -> "st";
            case 2 -> "nd";
            case 3 -> "rd";
            default -> "th";
        };
    }

    // ---------- FR-11: authors by nationality ----------

    @Transactional(readOnly = true)
    public List<NationalityGroupResponse> authorsByNationality() {
        Long ownerId = currentUser.id();
        Set<Long> booksWithReadReading = readingRepository.findAllByBookOwnerIdAndStatus(ownerId, READ).stream()
                .map(r -> r.getBook().getId())
                .collect(Collectors.toSet());

        // author id -> books of that author with at least one Read reading (books without authors never appear)
        Map<Long, List<Book>> booksReadByAuthor = new HashMap<>();
        for (Book book : bookRepository.findAllByOwnerId(ownerId)) {
            if (booksWithReadReading.contains(book.getId())) {
                book.getAuthors().forEach(a -> booksReadByAuthor.computeIfAbsent(a.getId(), id -> new ArrayList<>()).add(book));
            }
        }

        Map<Optional<Country>, List<Author>> byCountry = authorRepository.findAllByOwnerId(ownerId).stream()
                .collect(Collectors.groupingBy(a -> Optional.ofNullable(a.getCountry())));

        // countries by name, Unknown last
        return byCountry.entrySet().stream()
                .sorted(Map.Entry.comparingByKey(Comparator.comparing(
                        (Optional<Country> key) -> key.map(Country::getName).orElse(null),
                        Comparator.nullsLast(String.CASE_INSENSITIVE_ORDER))))
                .map(entry -> new NationalityGroupResponse(
                        entry.getKey().map(Country::getId).orElse(null),
                        entry.getKey().map(Country::getName).orElse(UNKNOWN),
                        entry.getValue().stream()
                                .sorted(Comparator.comparing(Author::getName, String.CASE_INSENSITIVE_ORDER))
                                .map(a -> profile(a, booksReadByAuthor.getOrDefault(a.getId(), List.of())))
                                .toList()))
                .toList();
    }

    private AuthorProfile profile(Author author, List<Book> booksRead) {
        return new AuthorProfile(author.getId(), author.getName(), author.getBirthDate(), author.getDeathDate(),
                ageOf(author.getBirthDate(), author.getDeathDate()),
                booksRead.stream()
                        .sorted(Comparator.comparing(Book::getTitle, String.CASE_INSENSITIVE_ORDER))
                        .map(BookSummaryResponse::from)
                        .toList());
    }

    // Age at death, or current age if alive; unknown without a birth date
    static Integer ageOf(LocalDate birthDate, LocalDate deathDate) {
        if (birthDate == null) {
            return null;
        }
        LocalDate end = deathDate != null ? deathDate : LocalDate.now();
        return Period.between(birthDate, end).getYears();
    }

    // ---------- FR-12: statistics ----------

    @Transactional(readOnly = true)
    public StatsResponse stats() {
        List<Reading> readings = readingRepository.findAllByBookOwnerId(currentUser.id());
        List<Reading> graded = readings.stream().filter(r -> r.getGrade() != null).toList();

        // "books read per year" counts only readings with status Read
        List<YearCount> booksReadPerYear = readings.stream()
                .filter(r -> READ.equals(r.getStatus()) && r.getYearRead() != null)
                .collect(Collectors.groupingBy(Reading::getYearRead, TreeMap::new, Collectors.counting()))
                .entrySet().stream()
                .map(e -> new YearCount(e.getKey(), e.getValue()))
                .toList();

        List<YearAverage> averageGradePerYear = graded.stream()
                .filter(r -> r.getYearRead() != null)
                .collect(Collectors.groupingBy(Reading::getYearRead, TreeMap::new, Collectors.toList()))
                .entrySet().stream()
                .map(e -> new YearAverage(e.getKey(), average(e.getValue()), e.getValue().size()))
                .toList();

        // a book with authors from two countries counts once for each country
        Map<String, List<Reading>> byNationality = new TreeMap<>(String.CASE_INSENSITIVE_ORDER);
        for (Reading r : graded) {
            r.getBook().getAuthors().stream()
                    .map(a -> a.getCountry() != null ? a.getCountry().getName() : UNKNOWN)
                    .distinct()
                    .forEach(country -> byNationality.computeIfAbsent(country, k -> new ArrayList<>()).add(r));
        }

        Map<String, List<Reading>> byForm = graded.stream()
                .collect(Collectors.groupingBy(r -> Objects.requireNonNullElse(r.getBook().getForm(), UNKNOWN),
                        () -> new TreeMap<>(String.CASE_INSENSITIVE_ORDER), Collectors.toList()));

        List<TopBook> topBooks = graded.stream()
                .collect(Collectors.groupingBy(Reading::getBook))
                .entrySet().stream()
                .map(e -> new TopBook(e.getKey().getId(), e.getKey().getTitle(),
                        e.getKey().getAuthors().stream().map(Author::getName).toList(),
                        average(e.getValue()), e.getValue().size()))
                .sorted(Comparator.comparingDouble(TopBook::averageGrade).reversed()
                        .thenComparing(TopBook::title, String.CASE_INSENSITIVE_ORDER))
                .limit(TOP_BOOKS)
                .toList();

        return new StatsResponse(booksReadPerYear, averageGradePerYear,
                groupAverages(byNationality), groupAverages(byForm), topBooks);
    }

    // groups by average grade, best first; Unknown always last
    private static List<GroupAverage> groupAverages(Map<String, List<Reading>> groups) {
        return groups.entrySet().stream()
                .map(e -> new GroupAverage(e.getKey(), average(e.getValue()), e.getValue().size()))
                .sorted(Comparator.comparing((GroupAverage g) -> UNKNOWN.equals(g.name()))
                        .thenComparing(Comparator.comparingDouble(GroupAverage::average).reversed()))
                .toList();
    }

    private static double average(List<Reading> graded) {
        double avg = graded.stream().mapToDouble(Reading::getGrade).average().orElse(0);
        return Math.round(avg * 100) / 100.0;
    }
}
