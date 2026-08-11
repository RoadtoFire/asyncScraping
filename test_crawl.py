import unittest
from unittest.mock import patch
from crawl import normalize_url, get_heading_from_html, get_first_paragraph_from_html, get_urls_from_html, get_images_from_html, extract_page_data, crawl_page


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


    def test_extract_page_data_basic(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://crawler-test.com/link1"],
            "image_urls": ["https://crawler-test.com/image1.jpg"],
        }
        self.assertEqual(actual, expected)



        second_input_url = "https://google-test.com"
        second_input_body = """<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <p>This is the second paragraph</p>
            <a href="/link1">Link 1</a>
            <a href="/link2">Link2</a>
            <img src="/image2.jpg" alt="Image 1">
        </body></html>"""
        second_actual = extract_page_data(second_input_body, second_input_url)
        second_expected = {
            "url": "https://google-test.com",
            "heading": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://google-test.com/link1", "https://google-test.com/link2"],
            "image_urls": ["https://google-test.com/image2.jpg"],
        }
        self.assertEqual(second_actual, second_expected)




        third_input_url = "https://bootdev-test.com"
        third_input_body = """<html><body>
            <h1>Test Title</h1>
            <h3>Test sub heading</h2>
            <p>This is the first paragraph.</p>
            <p>Random</p>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>"""
        third_actual = extract_page_data(third_input_body, third_input_url)
        third_expected = {
            "url": "https://bootdev-test.com",
            "heading": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": [],
            "image_urls": ["https://bootdev-test.com/image1.jpg"],
        }
        self.assertEqual(third_actual, third_expected)

    # --- normalize_url edge cases ---

    def test_normalize_url_query_string_dropped(self):
        self.assertEqual(
            normalize_url("https://www.boot.dev/blog/path?page=2"),
            "www.boot.dev/blog/path",
        )

    def test_normalize_url_fragment_dropped(self):
        self.assertEqual(
            normalize_url("https://www.boot.dev/blog/path#section"),
            "www.boot.dev/blog/path",
        )

    def test_normalize_url_http_and_https_are_equal(self):
        self.assertEqual(
            normalize_url("http://boot.dev/path"),
            normalize_url("https://boot.dev/path"),
        )

    def test_normalize_url_no_path(self):
        self.assertEqual(normalize_url("https://boot.dev"), "boot.dev")

    def test_normalize_url_with_port(self):
        self.assertEqual(
            normalize_url("https://localhost:8080/path"),
            "localhost:8080/path",
        )

    def test_normalize_url_multiple_trailing_slashes(self):
        # Known limitation: only a single trailing slash is stripped, so a
        # double trailing slash still leaves one behind. Pinning current
        # behavior here rather than the "fully normalized" ideal.
        self.assertEqual(
            normalize_url("https://boot.dev/path//"),
            "boot.dev/path/",
        )

    # --- get_heading_from_html edge cases ---

    def test_get_heading_from_html_missing_h1(self):
        # BUG: soup.find("h1") returns None when there's no <h1>, and the
        # code calls .get_text() on it before the isinstance check, raising
        # AttributeError instead of returning "".
        self.assertEqual(
            get_heading_from_html("<html><body><p>no heading here</p></body></html>"),
            "",
        )

    def test_get_heading_from_html_empty_html(self):
        # Same underlying bug as above, triggered by an empty document.
        self.assertEqual(get_heading_from_html(""), "")

    def test_get_heading_from_html_multiple_h1_returns_first(self):
        self.assertEqual(
            get_heading_from_html(
                "<html><body><h1>First</h1><h1>Second</h1></body></html>"
            ),
            "First",
        )

    def test_get_heading_from_html_nested_tags(self):
        self.assertEqual(
            get_heading_from_html("<html><body><h1>Hello <span>World</span></h1></body></html>"),
            "Hello World",
        )

    def test_get_heading_from_html_whitespace_only(self):
        self.assertEqual(
            get_heading_from_html("<html><body><h1>   </h1></body></html>"),
            "",
        )

    # --- get_first_paragraph_from_html edge cases ---

    def test_get_first_paragraph_from_html_no_p_anywhere(self):
        # BUG: same None.get_text() issue as get_heading_from_html - hits it
        # in both the <main> lookup and the except-fallback when no <p>
        # exists anywhere in the document.
        self.assertEqual(
            get_first_paragraph_from_html("<html><body><h1>only heading</h1></body></html>"),
            "",
        )

    def test_get_first_paragraph_from_html_main_empty_falls_back_outside(self):
        actual = get_first_paragraph_from_html(
            "<html><body><main><h2>no p here</h2></main><p>outside p</p></body></html>"
        )
        self.assertEqual(actual, "outside p")

    def test_get_first_paragraph_from_html_malformed_markup(self):
        actual = get_first_paragraph_from_html(
            '<html><body><main><p>Unclosed para<main><p>Second</body>'
        )
        self.assertEqual(actual, "Unclosed paraSecond")

    # --- get_urls_from_html edge cases ---

    def test_get_urls_from_html_missing_href_falls_back_to_base(self):
        # <a> with no href attribute: link.get("href") is None, and
        # urljoin(base_url, None) resolves to base_url itself rather than
        # raising - pinning that behavior here.
        actual = get_urls_from_html(
            '<html><body><a>no href</a></body></html>', "https://x.com"
        )
        self.assertEqual(actual, ["https://x.com"])

    def test_get_urls_from_html_no_links(self):
        actual = get_urls_from_html(
            "<html><body><p>no links here</p></body></html>", "https://x.com"
        )
        self.assertEqual(actual, [])

    def test_get_urls_from_html_duplicates_not_deduped(self):
        actual = get_urls_from_html(
            '<html><body><a href="/a">1</a><a href="/a">2</a></body></html>',
            "https://x.com",
        )
        self.assertEqual(actual, ["https://x.com/a", "https://x.com/a"])

    def test_get_urls_from_html_fragment_only_link(self):
        actual = get_urls_from_html(
            '<html><body><a href="#top">Top</a></body></html>', "https://x.com/page"
        )
        self.assertEqual(actual, ["https://x.com/page#top"])

    def test_get_urls_from_html_mailto_and_tel_links(self):
        actual = get_urls_from_html(
            '<html><body><a href="mailto:a@b.com">Mail</a>'
            '<a href="tel:+123">Call</a></body></html>',
            "https://x.com",
        )
        self.assertEqual(actual, ["mailto:a@b.com", "tel:+123"])

    # --- get_images_from_html edge cases ---

    def test_get_images_from_html_no_images(self):
        actual = get_images_from_html(
            "<html><body><p>no images here</p></body></html>", "https://x.com"
        )
        self.assertEqual(actual, [])

    def test_get_images_from_html_mixed_present_and_missing_src(self):
        actual = get_images_from_html(
            '<html><body><img src="/a.png"><img><img src="/b.png"></body></html>',
            "https://x.com",
        )
        self.assertEqual(actual, ["https://x.com/a.png", "https://x.com/b.png"])

    def test_get_images_from_html_duplicates_not_deduped(self):
        actual = get_images_from_html(
            '<html><body><img src="/a.png"><img src="/a.png"></body></html>',
            "https://x.com",
        )
        self.assertEqual(
            actual, ["https://x.com/a.png", "https://x.com/a.png"]
        )

    # --- extract_page_data edge cases ---

    def test_extract_page_data_no_heading_or_paragraph(self):
        # Depends on the get_heading_from_html / get_first_paragraph_from_html
        # bugs above being fixed to degrade gracefully instead of raising.
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="/link1">Link 1</a></body></html>'
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": input_url,
            "heading": "",
            "first_paragraph": "",
            "outgoing_links": ["https://crawler-test.com/link1"],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_empty_html(self):
        input_url = "https://crawler-test.com"
        actual = extract_page_data("", input_url)
        expected = {
            "url": input_url,
            "heading": "",
            "first_paragraph": "",
            "outgoing_links": [],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)


    # --- crawl_page tests ---
    # All of these mock crawl.get_html so no real network calls are made.

    def test_crawl_page_single_page_no_links(self):
        pages = {
            "https://x.com": "<html><body><h1>Home</h1><p>Welcome</p></body></html>",
        }
        with patch("crawl.get_html", side_effect=lambda url: pages[url]):
            result = crawl_page("https://x.com")

        self.assertIsInstance(result, dict)
        self.assertEqual(list(result.keys()), ["x.com"])
        self.assertEqual(result["x.com"]["heading"], "Home")
        self.assertEqual(result["x.com"]["outgoing_links"], [])

    def test_crawl_page_follows_internal_link(self):
        pages = {
            "https://x.com": '<html><body><h1>Home</h1><a href="/about">About</a></body></html>',
            "https://x.com/about": "<html><body><h1>About</h1></body></html>",
        }
        with patch("crawl.get_html", side_effect=lambda url: pages[url]):
            result = crawl_page("https://x.com")

        self.assertEqual(sorted(result.keys()), ["x.com", "x.com/about"])
        self.assertEqual(result["x.com/about"]["heading"], "About")

    def test_crawl_page_dedupes_page_reached_twice(self):
        # A links to B, B links back to A - without dedup this recurses forever.
        pages = {
            "https://x.com": '<html><body><h1>Home</h1><a href="/about">About</a></body></html>',
            "https://x.com/about": '<html><body><h1>About</h1><a href="/">Home</a></body></html>',
        }
        call_log = []

        def fake_get_html(url):
            call_log.append(url)
            return pages[url]

        with patch("crawl.get_html", side_effect=fake_get_html):
            result = crawl_page("https://x.com")

        self.assertEqual(sorted(call_log), sorted(pages.keys()))
        self.assertEqual(len(call_log), 2)
        self.assertEqual(sorted(result.keys()), ["x.com", "x.com/about"])

    def test_crawl_page_skips_external_links(self):
        pages = {
            "https://x.com": '<html><body><h1>Home</h1><a href="https://external.com">External</a></body></html>',
        }

        def fake_get_html(url):
            if url not in pages:
                raise AssertionError(f"should not fetch external url: {url}")
            return pages[url]

        with patch("crawl.get_html", side_effect=fake_get_html):
            result = crawl_page("https://x.com")

        self.assertEqual(list(result.keys()), ["x.com"])
        self.assertEqual(result["x.com"]["outgoing_links"], ["https://external.com"])

    def test_crawl_page_normalizes_before_dedup(self):
        # Same page linked twice with different case/trailing slash - should
        # only be fetched once, keyed under one normalized entry.
        pages = {
            "https://x.com": (
                '<html><body><h1>Home</h1>'
                '<a href="/About">Link1</a>'
                '<a href="/about/">Link2</a>'
                '</body></html>'
            ),
            "https://x.com/About": "<html><body><h1>About</h1></body></html>",
        }
        call_log = []

        def fake_get_html(url):
            call_log.append(url)
            if url not in pages:
                raise AssertionError(f"unexpected fetch: {url}")
            return pages[url]

        with patch("crawl.get_html", side_effect=fake_get_html):
            result = crawl_page("https://x.com")

        self.assertEqual(call_log, ["https://x.com", "https://x.com/About"])
        self.assertEqual(sorted(result.keys()), ["x.com", "x.com/about"])

    def test_crawl_page_no_state_leak_between_independent_calls(self):
        # Guards against the mutable-default-argument bug: two unrelated
        # top-level crawls, neither passing page_data explicitly, must not
        # share state.
        pages_a = {"https://a.com": "<html><body><h1>A</h1></body></html>"}
        pages_b = {"https://b.com": "<html><body><h1>B</h1></body></html>"}

        with patch("crawl.get_html", side_effect=lambda url: pages_a[url]):
            result_a = crawl_page("https://a.com")

        with patch("crawl.get_html", side_effect=lambda url: pages_b[url]):
            result_b = crawl_page("https://b.com")

        self.assertEqual(list(result_a.keys()), ["a.com"])
        self.assertEqual(list(result_b.keys()), ["b.com"])
        self.assertNotIn("a.com", result_b)


if __name__ == "__main__":
    unittest.main()