package br.edu.unifal.reading_tracker.repository;

import br.edu.unifal.reading_tracker.entity.BookCover;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface BookCoverRepository extends JpaRepository<BookCover, Long> {

    List<BookCover> findAllByBookOwnerId(Long ownerId);
}
