package br.edu.unifal.reading_tracker.service;

import br.edu.unifal.reading_tracker.dto.request.LoginRequest;
import br.edu.unifal.reading_tracker.dto.request.RegisterRequest;
import br.edu.unifal.reading_tracker.dto.response.UserResponse;
import br.edu.unifal.reading_tracker.entity.AppUser;
import br.edu.unifal.reading_tracker.exception.ConflictException;
import br.edu.unifal.reading_tracker.exception.NotFoundException;
import br.edu.unifal.reading_tracker.exception.UnauthorizedException;
import br.edu.unifal.reading_tracker.repository.AppUserRepository;
import br.edu.unifal.reading_tracker.security.CurrentUserService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.AuthenticationException;
import org.springframework.security.core.context.SecurityContext;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.web.authentication.logout.SecurityContextLogoutHandler;
import org.springframework.security.web.context.SecurityContextRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class AuthService {

    private final AppUserRepository appUserRepository;
    private final PasswordEncoder passwordEncoder;
    private final AuthenticationManager authenticationManager;
    private final SecurityContextRepository securityContextRepository;
    private final CurrentUserService currentUserService;
    private final SeedService seedService;

    // Creates the account and loads the seed data into it (FR-07 per user)
    @Transactional
    public AppUser createUser(String username, String password) {
        String name = username.trim();
        if (appUserRepository.existsByUsernameIgnoreCase(name)) {
            throw new ConflictException("Username already taken: " + name);
        }

        AppUser user = new AppUser();
        user.setUsername(name);
        user.setPasswordHash(passwordEncoder.encode(password));
        appUserRepository.save(user);

        seedService.loadSeed(user);
        return user;
    }

    // Registers and logs in, so the client does not need a second request
    @Transactional
    public UserResponse register(RegisterRequest request, HttpServletRequest httpRequest,
                                 HttpServletResponse httpResponse) {
        AppUser user = createUser(request.username(), request.password());
        return login(new LoginRequest(user.getUsername(), request.password()), httpRequest, httpResponse);
    }

    public UserResponse login(LoginRequest request, HttpServletRequest httpRequest,
                              HttpServletResponse httpResponse) {
        Authentication authentication;
        try {
            authentication = authenticationManager.authenticate(
                    UsernamePasswordAuthenticationToken.unauthenticated(request.username().trim(), request.password()));
        } catch (AuthenticationException ex) {
            throw new UnauthorizedException("Invalid username or password");
        }

        // New session id on login (prevents session fixation)
        if (httpRequest.getSession(false) != null) {
            httpRequest.changeSessionId();
        }

        // Since Spring Security 6 the context must be saved explicitly, otherwise the next request is anonymous
        SecurityContext context = SecurityContextHolder.createEmptyContext();
        context.setAuthentication(authentication);
        SecurityContextHolder.setContext(context);
        securityContextRepository.saveContext(context, httpRequest, httpResponse);

        return me();
    }

    public void logout(HttpServletRequest httpRequest, HttpServletResponse httpResponse) {
        new SecurityContextLogoutHandler().logout(httpRequest, httpResponse,
                SecurityContextHolder.getContext().getAuthentication());
    }

    @Transactional(readOnly = true)
    public UserResponse me() {
        Long id = currentUserService.id();
        return appUserRepository.findById(id)
                .map(UserResponse::from)
                .orElseThrow(() -> new NotFoundException("User not found with id: " + id));
    }
}
