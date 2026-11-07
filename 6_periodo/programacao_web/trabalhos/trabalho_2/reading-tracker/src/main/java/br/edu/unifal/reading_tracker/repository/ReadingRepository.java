package br.edu.unifal.reading_tracker.repository;

import br.edu.unifal.reading_tracker.entity.Reading;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.JpaSpecificationExecutor;

import java.util.List;
import java.util.Optional;

// Readings have no owner column: they belong to the owner of their book
public interface ReadingRepository extends JpaRepository<Reading, Long>, JpaSpecificationExecutor<Reading> {

    List<Reading> findAllByBookOwnerIdAndStatus(Long ownerId, String status);

    List<Reading> findAllByBookOwnerId(Long ownerId);

    Optional<Reading> findByIdAndBookOwnerId(Long id, Long ownerId);

    // the book was already checked to belong to the user
    void deleteByBookId(Long bookId);

    List<Reading> findByBookId(Long bookId);
}
