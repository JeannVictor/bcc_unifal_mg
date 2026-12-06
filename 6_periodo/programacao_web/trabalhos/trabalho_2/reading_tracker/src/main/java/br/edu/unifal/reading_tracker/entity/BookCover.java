package br.edu.unifal.reading_tracker.entity;

import jakarta.persistence.*;
import lombok.*;

// Uploaded cover image, in its own table so listing books never loads the image bytes
@Entity
@Table(name = "book_cover")
@Getter @Setter @NoArgsConstructor
public class BookCover {

    @Id
    private Long id;                  // same value as the book id

    @MapsId
    @OneToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "book_id")
    private Book book;

    @Column(nullable = false, length = 50)
    private String contentType;

    @Lob
    @Column(nullable = false)
    private byte[] data;
}
