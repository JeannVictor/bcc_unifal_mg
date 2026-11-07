package br.edu.unifal.reading_tracker;

import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;

// In-memory database: tests never touch the data/ folder
@SpringBootTest(properties = "spring.datasource.url=jdbc:h2:mem:testdb")
class ReadingTrackerApplicationTests {

	@Test
	void contextLoads() {
	}

}
