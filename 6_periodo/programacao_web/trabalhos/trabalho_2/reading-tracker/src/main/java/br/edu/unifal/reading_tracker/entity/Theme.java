package br.edu.unifal.reading_tracker.entity;

import jakarta.persistence.*;
import lombok.*;

@Entity
// names are unique per user, not globally
@Table(uniqueConstraints = @UniqueConstraint(columnNames = {"owner_id", "name"}))
@Getter @Setter @NoArgsConstructor
public class Theme {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false)
    private String name;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)   // every record belongs to one user
    @JoinColumn(name = "owner_id", nullable = false)
    private AppUser owner;
}