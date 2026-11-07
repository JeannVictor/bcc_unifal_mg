package br.edu.unifal.reading_tracker.security;

import br.edu.unifal.reading_tracker.entity.AppUser;
import lombok.Getter;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.userdetails.UserDetails;

import java.util.Collection;
import java.util.List;

// Principal stored in the session: keeps the user id so services don't need to query it on every request
@Getter
public class AuthUser implements UserDetails {

    private final Long id;
    private final String username;
    private final String password;

    public AuthUser(AppUser user) {
        this.id = user.getId();
        this.username = user.getUsername();
        this.password = user.getPasswordHash();
    }

    @Override
    public Collection<? extends GrantedAuthority> getAuthorities() {
        return List.of();
    }
}
