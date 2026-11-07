package br.edu.unifal.reading_tracker.service;

import br.edu.unifal.reading_tracker.dto.response.CountryResponse;
import br.edu.unifal.reading_tracker.repository.CountryRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
@RequiredArgsConstructor
public class CountryService {

    private final CountryRepository countryRepository;

    // find all
    public List<CountryResponse> findAll() {
        return countryRepository.findAll().stream()
                .map(CountryResponse::from)
                .toList();
    }


}
