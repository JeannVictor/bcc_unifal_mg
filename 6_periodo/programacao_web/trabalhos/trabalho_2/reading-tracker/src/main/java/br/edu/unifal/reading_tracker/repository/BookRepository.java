package br.edu.unifal.reading_tracker.repository;

import br.edu.unifal.reading_tracker.entity.Book;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

// Every query is filtered by owner, so a user never sees another user's books
public interface BookRepository extends JpaRepository<Book,Long> {

    List<Book> findAllByOwnerId(Long ownerId);

    Optional<Book> findByIdAndOwnerId(Long id, Long ownerId);

    boolean existsByIdAndOwnerId(Long id, Long ownerId);

    // books without any cover (startup backfill of the seed covers, every user)
    List<Book> findAllByCoverUrlIsNullAndCoverVersionIsNull();

    // the author was already checked to belong to the user
    List<Book> findByAuthorsId(Long authorId);
}
