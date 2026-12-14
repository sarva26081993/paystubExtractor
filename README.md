Local PDF Paystub Extractor

A local Python pipeline that extracts structured JSON data from PDF paystubs using Ollama—keeping sensitive payroll documents completely on your machine without external API calls or API keys.

How It Works

PDF Rendering (PyMuPDF): Converts each page of the input PDF into a PNG image so both digital and scanned PDFs are handled consistently.

OCR & Table Extraction (glm-ocr): Reads each rendered page image and extracts text while preserving table and column structure.

Structured JSON Mapping (llama3.1 + Pydantic): Maps the extracted OCR text into a strict PaystubExtraction schema.

Prerequisites

Python 3.10+

Ollama installed on your machine (ollama.com)

Required Ollama models pulled locally:

glm-ocr

llama3.1

Setup & Installation

1. Navigate to the Project Folder

cd /Users/sarvajeetkadam/extractorLLM


2. Create and Activate a Virtual Environment

python3 -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows (Command Prompt)


3. Install Python Dependencies

pip install pymupdf ollama pydantic


4. Pull the Required Ollama Models

ollama pull glm-ocr
ollama pull llama3.1


Confirm both models are installed:

ollama list


Running the Project

1. Start the Ollama Server

If the Ollama desktop app is open in your macOS menu bar, the server is already running. Otherwise, start it in a separate terminal tab:

ollama serve


2. Place Your Paystub PDF

Put your input PDF (for example, sample_paystub.pdf) inside the project root directory.

3. Run the Script

python main.py


Sample Output

{
  "employer_name": "Acme Corp",
  "employee_name": "John Doe",
  "pay_period_start": "2026-11-01",
  "pay_period_end": "2026-11-30",
  "pay_date": "2026-12-01",
  "gross_pay": 5000.0,
  "total_deductions": 1000.0,
  "net_pay": 4000.0,
  "currency": "USD"
}


Project Structure

extractorLLM/
├── .venv/               # Python virtual environment
├── main.py              # Two-stage OCR + structured JSON extraction script
├── sample_paystub.pdf   # Sample input PDF paystub
└── README.md            # Setup and usage documentation


Troubleshooting

ConnectionError / Ollama not reachable: Verify that the local Ollama server is running:

curl http://localhost:11434


Model not found error: Ensure both glm-ocr and llama3.1 appear when running ollama list.

All fields returning null: Check the printed === GLM-OCR OUTPUT === output in the terminal to verify the PDF rendered properly and contains readable text.

No API Key Needed: Everything runs locally via http://localhost:11434, so no GEMINI_API_KEY, ANTHROPIC_API_KEY, or OLLAMA_API_KEY is required.
