
import pymupdf


def extract_text_from_pdf(file_path: str) -> str:
    """Extract readable text from a PDF document."""

    try:
        document = pymupdf.open(file_path)

        extracted_text = []

        for page_number, page in enumerate(document):
            text = page.get_text()
            extracted_text.append(text)

        document.close()

        result = "\n".join(extracted_text).strip()

        if not result:
            raise ValueError(
                "No text found. This PDF may be scanned."
            )

        return result

    except Exception as error:
        raise RuntimeError(
            f"PDF extraction failed: {error}"
        ) from error
