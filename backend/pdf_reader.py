from pypdf import PdfReader


reader=PdfReader("documents/sample_banking_policy.pdf")

for page in reader.pages:
    print(page.extract_text())