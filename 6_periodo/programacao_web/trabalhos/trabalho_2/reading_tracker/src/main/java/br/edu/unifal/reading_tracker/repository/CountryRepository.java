package br.edu.unifal.reading_tracker.repository;

import br.edu.unifal.reading_tracker.entity.Country;
import org.springframework.data.jpa.repository.JpaRepository;

public interface CountryRepository extends JpaRepository<Country,Long> {
}
