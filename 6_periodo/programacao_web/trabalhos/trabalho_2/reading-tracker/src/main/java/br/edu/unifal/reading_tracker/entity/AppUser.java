package br.edu.unifal.reading_tracker.entity;

import jakarta.persistence.*;
import lombok.*;

// "user" is a reserved word in H2 and PostgreSQL, hence the class and table names
@Entity
@Table(name = "app_user")
@Getter @Setter @NoArgsConstructor
public class AppUser {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, unique = true, length = 30)
    private String username;

    @Column(nullable = false)
    private String passwordHash;     // BCrypt hash, never the plain password
}
