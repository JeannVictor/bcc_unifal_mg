package br.edu.unifal.reading_tracker.service;

import br.edu.unifal.reading_tracker.dto.request.ThemeRequest;
import br.edu.unifal.reading_tracker.dto.response.ThemeResponse;
import br.edu.unifal.reading_tracker.entity.Theme;
import br.edu.unifal.reading_tracker.exception.ConflictException;
import br.edu.unifal.reading_tracker.exception.NotFoundException;
import br.edu.unifal.reading_tracker.repository.ThemeRepository;
import br.edu.unifal.reading_tracker.security.CurrentUserService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@RequiredArgsConstructor
public class ThemeService {

    private final ThemeRepository themeRepository;
    private final CurrentUserService currentUser;

    // find all
    @Transactional(readOnly = true)
    public List<ThemeResponse> findAll() {
        return themeRepository.findAllByOwnerId(currentUser.id()).stream()
                .map(ThemeResponse::from)
                .toList();
    }

    @Transactional(readOnly = true)
    public ThemeResponse getById(Long id) {
        Theme theme = themeRepository.findByIdAndOwnerId(id, currentUser.id())
                .orElseThrow(() -> new NotFoundException(
                        "Theme not found with id: " + id));
        return ThemeResponse.from(theme);
    }

    @Transactional
    public ThemeResponse createTheme (ThemeRequest request) {
        String name = request.name().trim();

        if (themeRepository.existsByNameIgnoreCaseAndOwnerId(name, currentUser.id())){
            throw new ConflictException("Theme already exists: " + name);
        }

        Theme theme = new Theme();
        theme.setName(name);
        theme.setOwner(currentUser.reference());
        themeRepository.save(theme);
        return ThemeResponse.from(theme);

    }
}
