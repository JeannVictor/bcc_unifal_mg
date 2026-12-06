package br.edu.unifal.reading_tracker.repository;

import br.edu.unifal.reading_tracker.entity.Theme;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Collection;
import java.util.List;
import java.util.Optional;

// Every query is filtered by owner, so a user never sees another user's themes
public interface ThemeRepository extends JpaRepository<Theme,Long> {

    List<Theme> findAllByOwnerId(Long ownerId);

    Optional<Theme> findByIdAndOwnerId(Long id, Long ownerId);

    List<Theme> findAllByIdInAndOwnerId(Collection<Long> ids, Long ownerId);

    boolean existsByNameIgnoreCaseAndOwnerId(String name, Long ownerId);

}
