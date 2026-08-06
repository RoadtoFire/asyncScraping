import unittest
from crawl import (
    normalize_url,
    get_heading_from_html,
    get_first_paragraph_from_html,
    get_urls_from_html,
    get_images_from_html,
)


class TestCrawl(unittest.TestCase):
    def test_normalize_url(self):
        input_url = "https://www.boot.dev/blog/path"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)
        self.assertEqual(
            normalize_url("https://www.google.com/search/images"),
            "www.google.com/search/images",
        )
        self.assertEqual(
            normalize_url("https://www.google.com/search/favs"),
            "www.google.com/search/favs",
        )

    def test_capitalized_url(self):
        input_url = "HTTPS://WWW.BOOT.DEV/BLOG/PATH"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)
        self.assertEqual(
            normalize_url("https://wWw.gOOgLe.cOM/search/ImaGes"),
            "www.google.com/search/images",
        )
        self.assertEqual(
            normalize_url("https://wWw.gOOGLE.cOM/SEARCH/ImaGes"),
            "www.google.com/search/images",
        )

    def test_trailing_slash_url(self):
        self.assertEqual(
            normalize_url("https://www.google.com/search/IMAGES/"),
            "www.google.com/search/images",
        )
        self.assertEqual(
            normalize_url("https://www.google.com/search/Images/"),
            "www.google.com/search/images",
        )
        self.assertEqual(
            normalize_url("https://www.google.com/search/ImAgEs/"),
            "www.google.com/search/images",
        )

    def test_get_heading_from_html(self):
        test_html = """
        <html>
            <body>
                <h1>Welcome to Boot.dev</h1>
                <main>
                    <p>Learn to code by building real projects.</p>
                    <p>This is the second paragraph.</p>
                </main>
            </body>
        </html>
        """
        self.assertEqual(get_heading_from_html(test_html), "Welcome to Boot.dev")
        self.assertEqual(
            get_heading_from_html("<html><body><h1>Test Title First</h1></body></html>"),
            "Test Title First",
        )

        input_body = "<html><body><h1>Test Title</h1></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Test Title"
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_main_priority(self):
        input_body = """
        <html><body>
            <p>Outside paragraph.</p>
            <main>
                <p>Main paragraph.</p>
            </main>
        </body></html>
        """
        actual = get_first_paragraph_from_html(input_body)
        expected = "Main paragraph."
        self.assertEqual(actual, expected)

        self.assertEqual(
            get_first_paragraph_from_html(
                "<html><body><h1>Test Title</h1><p>Random Paragraph</p></body></html>"
            ),
            "Random Paragraph",
        )

        self.assertEqual(
            get_first_paragraph_from_html(
                "<html><body><main><h1>Test Title</h1><p>Para in main</p></main></body></html>"
            ),
            "Para in main",
        )

    def test_get_urls_from_html_absolute(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="https://crawler-test.com">Boot.dev</a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com"]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_relative(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="/about">About</a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/about"]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_multiple_links(self):
        input_url = "https://crawler-test.com"
        input_body = """
        <html><body>
            <a href="/about">About</a>
            <a href="https://google.com">Google</a>
            <a href="/contact">Contact</a>
        </body></html>
        """
        actual = get_urls_from_html(input_body, input_url)
        expected = [
            "https://crawler-test.com/about",
            "https://google.com",
            "https://crawler-test.com/contact",
        ]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_relative(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img src="/logo.png" alt="Logo"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/logo.png"]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_absolute(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img src="https://example.com/image.jpg"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://example.com/image.jpg"]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_missing_src(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img alt="Logo"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = []
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()