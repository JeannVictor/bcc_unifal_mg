package br.edu.unifal.reading_tracker.entity;

import jakarta.persistence.*;
import lombok.*;
import java.util.ArrayList;
import java.util.List;

@Entity
@Getter @Setter @NoArgsConstructor
public class Book {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false)
    private String title;

    @ManyToMany
    @JoinTable(name = "book_authors",
            joinColumns = @JoinColumn(name = "book_id"),
            inverseJoinColumns = @JoinColumn(name = "author_id"))
    private List<Author> authors = new ArrayList<>();

    private Integer publicationYear;
    private String form;
    private String mode;
    private String content;

    @ManyToMany
    @JoinTable(name = "book_themes",
            joinColumns = @JoinColumn(name = "book_id"),
            inverseJoinColumns = @JoinColumn(name = "theme_id"))
    private List<Theme> themes = new ArrayList<>();

    @Column(length = 2048)
    private String coverUrl;          // external image (Open Library or pasted URL)

    private Long coverVersion;        // set when an image was uploaded (see BookCover); changes on every upload

    @ManyToOne(fetch = FetchType.LAZY, optional = false)   // every record belongs to one user
    @JoinColumn(name = "owner_id", nullable = false)
    private AppUser owner;
}