from bs4 import BeautifulSoup, Tag
from urllib.parse import urlsplit, urljoin

def normalize_url(url):
    # clean url
    normalize_string = url.lower()
    if normalize_string.endswith("/"):
        normalize_string = normalize_string[:-1]

    formatted_url = urlsplit(normalize_string)
    return f"{formatted_url.netloc}{formatted_url.path}"


def get_heading_from_html(html:str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    h1_tag = soup.find("h1")
    h1_text = h1_tag.get_text()

    return h1_text.strip() if isinstance(h1_tag, Tag) else ""



def get_first_paragraph_from_html(html:str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    try:
        main = soup.find("main")
        first_para = main.find("p")
        first_para_text = first_para.get_text()

    except:
        first_para = soup.find("p")
        first_para_text = first_para.get_text()

    return first_para_text if isinstance(first_para, Tag) else ""


def get_urls_from_html(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    raw_links = soup.find_all("a")

    try:
        parsed_links = []
        for link in raw_links:
            url = link.get("href")
            parsed_links.append(url)
    except Exception:
        return "No links found"

    absolute_urls = []
    for link in parsed_links:
        absolute_link = urljoin(base_url, link)
        absolute_urls.append(absolute_link)

    return absolute_urls

def get_images_from_html(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    raw_images = soup.find_all("img")

    
    parsed_images = []

    try:
        for image in raw_images:
            image_src = image.get("src")
            if image_src is None:
                continue
            parsed_images.append(image_src)
    except Exception:
        return "No images found"

    absolute_urls = []
    for parsed_image in parsed_images:
        absolute_link = urljoin(base_url, parsed_image)
        absolute_urls.append(absolute_link)

    return absolute_urls