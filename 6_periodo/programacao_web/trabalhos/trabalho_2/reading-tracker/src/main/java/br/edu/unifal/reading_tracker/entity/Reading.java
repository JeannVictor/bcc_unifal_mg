package br.edu.unifal.reading_tracker.entity;

import jakarta.persistence.*;
import lombok.*;

@Entity
@Getter @Setter @NoArgsConstructor
public class Reading {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(optional = false)       // every reading belongs to a book (and, through it, to the book's owner)
    @JoinColumn(name = "book_id", nullable = false)
    private Book book;

    @Column(nullable = false)
    private String status;

    private Integer yearRead;
    private Double grade;
    private String recommendedBy;
    private String priority;

    @Column(length = 4000)             // "Long text"
    private String notes;



}
