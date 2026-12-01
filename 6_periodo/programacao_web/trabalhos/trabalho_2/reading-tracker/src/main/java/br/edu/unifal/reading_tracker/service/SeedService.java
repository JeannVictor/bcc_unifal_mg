package br.edu.unifal.reading_tracker.service;

import br.edu.unifal.reading_tracker.entity.*;
import br.edu.unifal.reading_tracker.repository.*;
import br.edu.unifal.reading_tracker.security.CurrentUserService;
import br.edu.unifal.reading_tracker.seed.SeedData;
import lombok.RequiredArgsConstructor;
import org.springframework.core.io.ClassPathResource;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import tools.jackson.databind.ObjectMapper;

import java.io.InputStream;
import java.text.Normalizer;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class SeedService {

    private final ObjectMapper objectMapper;
    private final CountryRepository countryRepository;
    private final ThemeRepository themeRepository;
    private final AuthorRepository authorRepository;
    private final BookRepository bookRepository;
    private final ReadingRepository readingRepository;
    private final BookCoverRepository bookCoverRepository;
    private final CurrentUserService currentUser;

    public boolean hasCountries() {
        return countryRepository.count() > 0;
    }

    // Countries are shared by every user and loaded only once
    @Transactional
    public void loadCountries() {
        for (var s : readSeedFile().countries()) {
            Country c = new Country();
            c.setName(s.name());
            countryRepository.save(c);
        }
    }

    // Loads themes, authors, books and readings of the seed into one user's account
    @Transactional
    public void loadSeed(AppUser owner) {
        SeedData data = readSeedFile();

        // seed country id -> country already in the database (matched by name)
        Map<String, Country> countriesByName = countryRepository.findAll().stream()
                .collect(Collectors.toMap(Country::getName, Function.identity()));
        Map<Long, Country> countryMap = new HashMap<>();
        for (var s : data.countries()) {
            countryMap.put(s.id(), countriesByName.get(s.name()));
        }

        Map<Long, Theme> themeMap = new HashMap<>();
        for (var s : data.themes()) {
            Theme t = new Theme();
            t.setName(s.name());
            t.setOwner(owner);
            themeMap.put(s.id(), themeRepository.save(t));
        }

        Map<Long, Author> authorMap = new HashMap<>();
        for (var s : data.authors()) {
            Author a = new Author();
            a.setName(s.name());
            if (s.countryId() != null) a.setCountry(countryMap.get(s.countryId()));
            a.setBirthDate(s.birthDate());
            a.setDeathDate(s.deathDate());
            a.setOwner(owner);
            authorMap.put(s.id(), authorRepository.save(a));
        }

        Map<Long, Book> bookMap = new HashMap<>();
        for (var s : data.books()) {
            Book b = new Book();
            b.setTitle(s.title());
            b.setPublicationYear(s.publicationYear());
            b.setForm(s.form());
            b.setMode(s.mode());
            b.setContent(s.content());
            b.setCoverUrl(s.coverUrl() != null ? s.coverUrl() : seedCover(s.id()));
            b.setOwner(owner);
            if (s.authorIds() != null) {
                for (Long aid : s.authorIds()) {
                    Author a = authorMap.get(aid);
                    if (a != null) b.getAuthors().add(a);
                }
            }
            if (s.themeIds() != null) {
                for (Long tid : s.themeIds()) {
                    Theme t = themeMap.get(tid);
                    if (t != null) b.getThemes().add(t);
                }
            }
            bookMap.put(s.id(), bookRepository.save(b));
        }

        for (var s : data.readings()) {
            Reading r = new Reading();
            r.setBook(bookMap.get(s.bookId()));
            r.setStatus(s.status());
            r.setYearRead(s.yearRead());
            r.setGrade(s.grade());
            r.setRecommendedBy(s.recommendedBy());
            r.setPriority(s.priority());
            r.setNotes(s.notes());
            readingRepository.save(r);
        }

        System.out.println(">>> Seed data loaded.");
    }

    // ---------- covers of the seed books (seed-covers.json, kept apart from the instructor's seed.json) ----------

    /** Cover found on Open Library for one book of seed.json. */
    public record SeedCover(String title, String coverUrl) {}

    private Map<String, SeedCover> seedCovers;

    private String seedCover(Long seedBookId) {
        SeedCover cover = seedCovers().get(String.valueOf(seedBookId));
        return cover == null ? null : cover.coverUrl();
    }

    private Map<String, SeedCover> seedCovers() {
        if (seedCovers == null) {
            ClassPathResource resource = new ClassPathResource("seed-covers.json");
            if (!resource.exists()) {
                seedCovers = Map.of();
            } else {
                try (InputStream is = resource.getInputStream()) {
                    seedCovers = objectMapper.readValue(is,
                            objectMapper.getTypeFactory().constructMapType(HashMap.class, String.class, SeedCover.class));
                } catch (Exception e) {
                    throw new IllegalStateException("Failed to read seed-covers.json", e);
                }
            }
        }
        return seedCovers;
    }

    /**
     * Gives the seed's covers to books created before covers existed (same title as a seed book,
     * no cover yet). Runs at startup; a book that already has a cover is never touched.
     */
    @Transactional
    public int backfillSeedCovers() {
        Map<String, String> coverByTitle = new HashMap<>();
        seedCovers().values().forEach(c -> coverByTitle.put(key(c.title()), c.coverUrl()));
        if (coverByTitle.isEmpty()) return 0;

        int updated = 0;
        List<Book> withoutCover = bookRepository.findAllByCoverUrlIsNullAndCoverVersionIsNull();
        for (Book book : withoutCover) {
            String url = coverByTitle.get(key(book.getTitle()));
            if (url != null) {
                book.setCoverUrl(url);
                updated++;
            }
        }
        return updated;
    }

    private static String key(String title) {
        return Normalizer.normalize(title == null ? "" : title, Normalizer.Form.NFD)
                .replaceAll("\\p{M}", "").toLowerCase().trim();
    }

    private SeedData readSeedFile() {
        try (InputStream is = new ClassPathResource("seed.json").getInputStream()) {
            return objectMapper.readValue(is, SeedData.class);
        } catch (Exception e) {
            throw new IllegalStateException("Failed to read seed.json", e);
        }
    }

    // Deletes only the data of one user; countries and other users are untouched
    @Transactional
    public void clearUserData(Long ownerId) {
        readingRepository.deleteAll(readingRepository.findAllByBookOwnerId(ownerId));
        bookCoverRepository.deleteAll(bookCoverRepository.findAllByBookOwnerId(ownerId));
        bookRepository.deleteAll(bookRepository.findAllByOwnerId(ownerId));
        authorRepository.deleteAll(authorRepository.findAllByOwnerId(ownerId));
        themeRepository.deleteAll(themeRepository.findAllByOwnerId(ownerId));
        // Hibernate runs INSERTs before DELETEs on flush: without this, reloading the seed would
        // hit the (owner_id, name) unique constraint of authors and themes
        bookRepository.flush();
    }

    // Restores the seed data of the logged-in user
    @Transactional
    public void reset() {
        clearUserData(currentUser.id());
        loadSeed(currentUser.reference());
    }
}
