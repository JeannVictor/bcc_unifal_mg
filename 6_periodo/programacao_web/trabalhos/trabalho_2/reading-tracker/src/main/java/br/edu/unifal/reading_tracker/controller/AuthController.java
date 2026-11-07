package br.edu.unifal.reading_tracker.controller;

import br.edu.unifal.reading_tracker.dto.request.LoginRequest;
import br.edu.unifal.reading_tracker.dto.request.RegisterRequest;
import br.edu.unifal.reading_tracker.dto.response.UserResponse;
import br.edu.unifal.reading_tracker.service.AuthService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

import static br.edu.unifal.reading_tracker.config.OpenApiConfig.*;

@RestController
@RequestMapping("/api/auth")
@RequiredArgsConstructor
@Tag(name = "Auth")
public class AuthController {

    private final AuthService authService;

    @PostMapping("/register")
    @ResponseStatus(HttpStatus.CREATED)
    @Operation(summary = "Create an account",
            description = "Creates the user, loads the seed data into the new account and logs in (session cookie).")
    @ApiResponse(responseCode = "201", description = "Account created and logged in")
    @ApiResponse(responseCode = "400", ref = BAD_REQUEST)
    @ApiResponse(responseCode = "409", ref = CONFLICT)
    public UserResponse register(@Valid @RequestBody RegisterRequest request,
                                 HttpServletRequest httpRequest, HttpServletResponse httpResponse) {
        return authService.register(request, httpRequest, httpResponse);
    }

    @PostMapping("/login")
    @Operation(summary = "Log in", description = "Starts a session. The `JSESSIONID` cookie authenticates the next requests.")
    @ApiResponse(responseCode = "200", description = "Logged in")
    @ApiResponse(responseCode = "400", ref = BAD_REQUEST)
    @ApiResponse(responseCode = "401", ref = UNAUTHORIZED)
    public UserResponse login(@Valid @RequestBody LoginRequest request,
                              HttpServletRequest httpRequest, HttpServletResponse httpResponse) {
        return authService.login(request, httpRequest, httpResponse);
    }

    @PostMapping("/logout")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    @Operation(summary = "Log out", description = "Ends the session.")
    @ApiResponse(responseCode = "204", description = "Logged out")
    public void logout(HttpServletRequest httpRequest, HttpServletResponse httpResponse) {
        authService.logout(httpRequest, httpResponse);
    }

    @GetMapping("/me")
    @Operation(summary = "Current user", description = "Returns the logged-in user, or `401` when there is no session.")
    @ApiResponse(responseCode = "200", description = "The logged-in user")
    public UserResponse me() {
        return authService.me();
    }
}
