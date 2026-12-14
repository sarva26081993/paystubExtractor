from typing import Optional
import fitz  # pymupdf
from ollama import chat
from pydantic import BaseModel, Field


class PaystubExtraction(BaseModel):
    employer_name: Optional[str] = Field(default=None, description="Company or employer name")
    employee_name: Optional[str] = Field(default=None, description="Employee full name")
    pay_period_start: Optional[str] = Field(default=None, description="Pay period start date (YYYY-MM-DD if clear)")
    pay_period_end: Optional[str] = Field(default=None, description="Pay period end date (YYYY-MM-DD if clear)")
    pay_date: Optional[str] = Field(default=None, description="Payment/credit date")
    gross_pay: Optional[float] = Field(default=None, description="Gross earnings for the period")
    total_deductions: Optional[float] = Field(default=None, description="Total deductions or taxes")
    net_pay: Optional[float] = Field(default=None, description="Net take-home pay")
    currency: Optional[str] = Field(default=None, description="Currency code or symbol, e.g. INR, USD")


def pdf_to_page_pngs(pdf_path: str, dpi: int = 150) -> list[bytes]:
    doc = fitz.open(pdf_path)
    return [page.get_pixmap(dpi=dpi).tobytes("png") for page in doc]


def ocr_pdf_with_glm(pdf_path: str, ocr_model: str = "glm-ocr") -> str:
    page_images = pdf_to_page_pngs(pdf_path)
    extracted_pages: list[str] = []

    for idx, img_bytes in enumerate(page_images, start=1):
        res = chat(
            model=ocr_model,
            messages=[
                {
                    "role": "user",
                    "content": "Extract all text and tables from this paystub page accurately.",
                    "images": [img_bytes],
                }
            ],
            options={"temperature": 0},
        )
        extracted_pages.append(f"--- PAGE {idx} ---\n{res.message.content or ''}")

    return "\n\n".join(extracted_pages).strip()


def extract_paystub_fields(ocr_text: str, parser_model: str = "llama3.1") -> PaystubExtraction:
    response = chat(
        model=parser_model,
        messages=[
            {
                "role": "user",
                "content": (
                    "Extract the paystub fields from the OCR text below into the requested JSON schema. "
                    "Map common equivalents (e.g., Company -> employer_name, Take Home -> net_pay). "
                    "Use null only when genuinely absent.\n\n"
                    f"{ocr_text}"
                ),
            }
        ],
        format=PaystubExtraction.model_json_schema(),
        options={"temperature": 0},
    )
    return PaystubExtraction.model_validate_json(response.message.content)


if __name__ == "__main__":
    ocr_text = ocr_pdf_with_glm("sample2.pdf", ocr_model="glm-ocr")
    print("=== GLM-OCR OUTPUT ===")
    print(ocr_text)

    result = extract_paystub_fields(ocr_text, parser_model="llama3.1")
    print("\n=== STRUCTURED PAYSTUB JSON ===")
    print(result.model_dump_json(indent=2))