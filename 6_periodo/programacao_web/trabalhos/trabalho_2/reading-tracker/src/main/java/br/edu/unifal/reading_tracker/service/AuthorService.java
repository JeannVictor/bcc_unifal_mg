package br.edu.unifal.reading_tracker.service;

import br.edu.unifal.reading_tracker.dto.request.AuthorRequest;
import br.edu.unifal.reading_tracker.dto.response.AuthorResponse;
import br.edu.unifal.reading_tracker.dto.response.ErrorResponse;
import br.edu.unifal.reading_tracker.entity.Author;
import br.edu.unifal.reading_tracker.entity.Book;
import br.edu.unifal.reading_tracker.entity.Country;
import br.edu.unifal.reading_tracker.exception.ConflictException;
import br.edu.unifal.reading_tracker.exception.NotFoundException;
import br.edu.unifal.reading_tracker.exception.ValidationException;
import br.edu.unifal.reading_tracker.repository.AuthorRepository;
import br.edu.unifal.reading_tracker.repository.BookRepository;
import br.edu.unifal.reading_tracker.repository.CountryRepository;
import br.edu.unifal.reading_tracker.security.CurrentUserService;
import org.springframework.transaction.annotation.Transactional;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class AuthorService {

    private final AuthorRepository authorRepository;
    private final CountryRepository countryRepository;
    private final BookRepository bookRepository;
    private final CurrentUserService currentUser;

    // find all
    @Transactional(readOnly = true)
    public List<AuthorResponse> findAll() {
        return authorRepository.findAllByOwnerId(currentUser.id()).stream()
                .map(AuthorResponse::from)
                .toList();
    }

    // get author by ID
    @Transactional(readOnly = true)
    public AuthorResponse getAuthorById(Long id) {
        Author author = authorRepository.findByIdAndOwnerId(id, currentUser.id())
                .orElseThrow(() -> new NotFoundException("Author not found with id: " + id));
        return AuthorResponse.from(author);
    }

    // Create an author
    @Transactional
    public AuthorResponse createAuthor(AuthorRequest request) {
        String name = request.name().trim();

        if (authorRepository.existsByNameIgnoreCaseAndOwnerId(name, currentUser.id())) {
            throw new ConflictException("Author name already exists: " + name);
        }

        List<ErrorResponse.FieldErrorResponse> errors = new ArrayList<>();
        validateDates(request, errors);
        Country country = validateAndLoadCountry(request, errors);

        if (!errors.isEmpty()) {
            throw new ValidationException(errors);
        }

        Author author = new Author();
        author.setOwner(currentUser.reference());
        apply(author,request,country);
        authorRepository.save(author);
        return AuthorResponse.from(author);
    }

    // Update an author
    @Transactional
    public AuthorResponse updateAuthor(Long authorId, AuthorRequest request) {
        Author author = authorRepository.findByIdAndOwnerId(authorId, currentUser.id())
                .orElseThrow(() -> new NotFoundException("Author not found with id: " + authorId));

        String name = request.name().trim();

        if (authorRepository.existsByNameIgnoreCaseAndOwnerIdAndIdNot(name, currentUser.id(), authorId)) {
            throw new ConflictException("Author name already exists: " + name);
        }

        List<ErrorResponse.FieldErrorResponse> errors = new ArrayList<>();
        validateDates(request, errors);
        Country country = validateAndLoadCountry(request, errors);

        if (!errors.isEmpty()) {
            throw new ValidationException(errors);
        }

        apply(author, request, country);
        authorRepository.save(author);
        return AuthorResponse.from(author);
    }

    // Delete an author
    @Transactional
    public void deleteAuthor(Long id) {
        Author author = authorRepository.findByIdAndOwnerId(id, currentUser.id())
                .orElseThrow(() -> new NotFoundException("Author not found with id: " + id));

        List<Book> books = bookRepository.findByAuthorsId(id);
        if (!books.isEmpty()) {
            String titles = books.stream().map(Book::getTitle).collect(Collectors.joining(", "));
            String noun = books.size() == 1 ? "book" : "books";
            throw new ConflictException(
                    "Author is linked to " + books.size() + " " + noun + ": " + titles);
        }

        authorRepository.delete(author);
    }

    private void apply(Author author, AuthorRequest request, Country country){
        String name = request.name().trim();

        author.setName(name);
        author.setBirthDate(request.birthDate());
        author.setDeathDate(request.deathDate());
        author.setCountry(country);
    }

    private void validateDates(AuthorRequest request, List<ErrorResponse.FieldErrorResponse> errors) {
        LocalDate today = LocalDate.now();
        if (request.birthDate() != null && request.birthDate().isAfter(today)) {
            errors.add(new ErrorResponse.FieldErrorResponse("birthDate", "Birth date cannot be in the future"));
        }
        if (request.birthDate() != null && request.deathDate() != null
                && !request.deathDate().isAfter(request.birthDate())) {
            errors.add(new ErrorResponse.FieldErrorResponse("deathDate", "Death date must be after birth date"));
        }
    }

    private Country validateAndLoadCountry(AuthorRequest request,
                                           List<ErrorResponse.FieldErrorResponse> errors) {
        if (request.countryId() == null){
            return null;
        }

        return countryRepository.findById(request.countryId())
                .orElseGet(() -> {
                    errors.add(new ErrorResponse.FieldErrorResponse(
                            "countryId", "Country not found: " + request.countryId()));
                    return null;
                });
    }

}
