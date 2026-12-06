package br.edu.unifal.reading_tracker.repository;

import br.edu.unifal.reading_tracker.entity.Author;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Collection;
import java.util.List;
import java.util.Optional;

// Every query is filtered by owner, so a user never sees another user's authors
public interface AuthorRepository extends JpaRepository<Author,Long> {

    List<Author> findAllByOwnerId(Long ownerId);

    Optional<Author> findByIdAndOwnerId(Long id, Long ownerId);

    List<Author> findAllByIdInAndOwnerId(Collection<Long> ids, Long ownerId);

    boolean existsByNameIgnoreCaseAndOwnerId(String name, Long ownerId);
    boolean existsByNameIgnoreCaseAndOwnerIdAndIdNot(String name, Long ownerId, Long id);

}
