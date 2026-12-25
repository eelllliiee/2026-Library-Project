
import re

def parse_book_phrase(phrase):
    """
    Expected format:
        Author [author name], Book [book title]

    Also accepts:
        Author [author name]. Book [book title]
    """

    phrase = phrase.strip()

    pattern = re.compile(
        r"author\s+(.+?)\s*[,;.]?\s*"
        r"book\s+(.+?)\s*[.!?]*$",
        re.IGNORECASE
    )

    match = pattern.search(phrase)

    if not match:
        return {
            "author": "",
            "title": "",
            "success": False,
            "original": phrase
        }

    author = match.group(1).strip(" ,;.")
    title = match.group(2).strip(" ,;.")

    if not author or not title:
        return {
            "author": "",
            "title": "",
            "success": False,
            "original": phrase
        }

    return {
        "author": author,
        "title": title,
        "success": True,
        "original": phrase
    }
