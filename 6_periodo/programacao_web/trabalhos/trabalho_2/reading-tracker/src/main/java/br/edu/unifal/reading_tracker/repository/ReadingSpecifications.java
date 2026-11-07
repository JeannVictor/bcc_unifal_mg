package br.edu.unifal.reading_tracker.repository;

import br.edu.unifal.reading_tracker.dto.request.ReadingFilter;
import br.edu.unifal.reading_tracker.entity.Author;
import br.edu.unifal.reading_tracker.entity.Book;
import br.edu.unifal.reading_tracker.entity.Reading;
import br.edu.unifal.reading_tracker.entity.Theme;
import jakarta.persistence.criteria.Join;
import jakarta.persistence.criteria.JoinType;
import jakarta.persistence.criteria.Predicate;
import org.springframework.data.jpa.domain.Specification;

import java.util.ArrayList;
import java.util.List;

// Builds the WHERE clause of GET /api/readings from the filters that were sent (FR-08)
public final class ReadingSpecifications {

    private ReadingSpecifications() {
    }

    public static Specification<Reading> matching(Long ownerId, ReadingFilter filter) {
        return (root, query, cb) -> {
            Join<Reading, Book> book = root.join("book");
            List<Predicate> predicates = new ArrayList<>();

            predicates.add(cb.equal(book.get("owner").get("id"), ownerId));

            if (hasText(filter.status())) {
                predicates.add(cb.equal(root.get("status"), filter.status().trim()));
            }
            if (filter.yearRead() != null) {
                predicates.add(cb.equal(root.get("yearRead"), filter.yearRead()));
            }
            if (hasText(filter.form())) {
                predicates.add(cb.equal(book.get("form"), filter.form().trim()));
            }
            if (filter.authorId() != null) {
                Join<Book, Author> author = book.join("authors");
                predicates.add(cb.equal(author.get("id"), filter.authorId()));
            }
            if (filter.themeId() != null) {
                Join<Book, Theme> theme = book.join("themes");
                predicates.add(cb.equal(theme.get("id"), filter.themeId()));
            }
            if (hasText(filter.q())) {
                String pattern = "%" + filter.q().trim().toLowerCase() + "%";
                Join<Book, Author> author = book.join("authors", JoinType.LEFT);   // books without authors still match by title
                predicates.add(cb.or(
                        cb.like(cb.lower(book.get("title")), pattern),
                        cb.like(cb.lower(author.get("name")), pattern)));
            }

            query.distinct(true);   // joins with authors/themes would repeat a reading once per match
            return cb.and(predicates.toArray(Predicate[]::new));
        };
    }

    private static boolean hasText(String value) {
        return value != null && !value.isBlank();
    }
}
