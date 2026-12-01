package br.edu.unifal.reading_tracker.service;

import br.edu.unifal.reading_tracker.dto.response.BookResponse;
import br.edu.unifal.reading_tracker.entity.Book;
import br.edu.unifal.reading_tracker.entity.BookCover;
import br.edu.unifal.reading_tracker.exception.NotFoundException;
import br.edu.unifal.reading_tracker.exception.ValidationException;
import br.edu.unifal.reading_tracker.repository.BookCoverRepository;
import br.edu.unifal.reading_tracker.repository.BookRepository;
import br.edu.unifal.reading_tracker.security.CurrentUserService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.util.Arrays;
import java.util.Map;

// Cover images uploaded by the user, stored in the database (table book_cover)
@Service
@RequiredArgsConstructor
public class BookCoverService {

    public static final long MAX_BYTES = 2 * 1024 * 1024;

    // accepted types and the first bytes ("magic number") each file must start with
    private static final Map<String, byte[]> SIGNATURES = Map.of(
            "image/jpeg", new byte[]{(byte) 0xFF, (byte) 0xD8, (byte) 0xFF},
            "image/png", new byte[]{(byte) 0x89, 'P', 'N', 'G'},
            "image/gif", new byte[]{'G', 'I', 'F', '8'},
            "image/webp", new byte[]{'R', 'I', 'F', 'F'});

    public record CoverImage(String contentType, byte[] data) {}

    private final BookRepository bookRepository;
    private final BookCoverRepository bookCoverRepository;
    private final CurrentUserService currentUser;

    @Transactional
    public BookResponse upload(Long bookId, MultipartFile file) {
        Book book = ownedBook(bookId);
        byte[] data = validate(file);

        BookCover cover = bookCoverRepository.findById(bookId).orElseGet(() -> {
            BookCover created = new BookCover();
            created.setBook(book);
            return created;
        });
        cover.setContentType(file.getContentType());
        cover.setData(data);
        bookCoverRepository.save(cover);

        book.setCoverUrl(null);                           // the uploaded image replaces an external URL
        book.setCoverVersion(System.currentTimeMillis()); // new version, so browsers do not show the old image
        return BookResponse.from(book);
    }

    @Transactional(readOnly = true)
    public CoverImage read(Long bookId) {
        ownedBook(bookId);
        BookCover cover = bookCoverRepository.findById(bookId)
                .orElseThrow(() -> new NotFoundException("Cover not found for book with id: " + bookId));
        return new CoverImage(cover.getContentType(), cover.getData());
    }

    /** Removes the cover, uploaded or external. */
    @Transactional
    public void delete(Long bookId) {
        Book book = ownedBook(bookId);
        bookCoverRepository.findById(bookId).ifPresent(bookCoverRepository::delete);
        book.setCoverVersion(null);
        book.setCoverUrl(null);
    }

    private Book ownedBook(Long bookId) {
        return bookRepository.findByIdAndOwnerId(bookId, currentUser.id())
                .orElseThrow(() -> new NotFoundException("Book not found with id: " + bookId));
    }

    private byte[] validate(MultipartFile file) {
        if (file == null || file.isEmpty()) {
            throw new ValidationException("cover", "Choose an image file");
        }
        if (file.getSize() > MAX_BYTES) {
            throw new ValidationException("cover", "Image must be at most 2 MB");
        }
        byte[] signature = SIGNATURES.get(file.getContentType());
        if (signature == null) {
            throw new ValidationException("cover", "Image must be JPEG, PNG, WebP or GIF");
        }
        byte[] data;
        try {
            data = file.getBytes();
        } catch (IOException e) {
            throw new ValidationException("cover", "The image could not be read");
        }
        // the declared type must match the real content, so nothing else is ever served as an image
        if (data.length < signature.length || !Arrays.equals(Arrays.copyOf(data, signature.length), signature)) {
            throw new ValidationException("cover", "The file is not a valid image");
        }
        return data;
    }
}
