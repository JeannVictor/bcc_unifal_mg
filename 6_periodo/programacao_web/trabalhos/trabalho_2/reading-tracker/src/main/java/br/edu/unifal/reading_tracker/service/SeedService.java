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
import java.util.HashMap;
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
