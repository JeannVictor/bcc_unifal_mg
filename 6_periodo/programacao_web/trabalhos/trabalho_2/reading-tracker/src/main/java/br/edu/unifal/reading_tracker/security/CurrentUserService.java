package br.edu.unifal.reading_tracker.security;

import br.edu.unifal.reading_tracker.entity.AppUser;
import br.edu.unifal.reading_tracker.exception.UnauthorizedException;
import br.edu.unifal.reading_tracker.repository.AppUserRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Service;

// Gives the services the logged-in user, so every query can be filtered by owner
@Service
@RequiredArgsConstructor
public class CurrentUserService {

    private final AppUserRepository appUserRepository;

    public Long id() {
        Authentication auth = SecurityContextHolder.getContext().getAuthentication();
        if (auth == null || !(auth.getPrincipal() instanceof AuthUser user)) {
            throw new UnauthorizedException("Authentication required");
        }
        return user.getId();
    }

    // Reference without a SELECT: enough to set as the owner of a new record
    public AppUser reference() {
        return appUserRepository.getReferenceById(id());
    }
}
