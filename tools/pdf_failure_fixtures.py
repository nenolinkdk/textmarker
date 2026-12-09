from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader, PdfWriter

ROOT=Path(__file__).parents[1]/"tests/fixtures/pdf_silent_errors/failures"
def main():
    ROOT.mkdir(parents=True,exist_ok=True)
    valid=ROOT/"valid_source.pdf"; c=canvas.Canvas(str(valid),pagesize=A4); c.drawString(72,760,"Known text"); c.save()
    data=valid.read_bytes()
    (ROOT/"truncated.pdf").write_bytes(data[:-30]); (ROOT/"invalid_content.pdf").write_bytes(b"not a PDF document")
    writer=PdfWriter(); writer.append_pages_from_reader(PdfReader(str(valid))); writer.encrypt("secret")
    with (ROOT/"encrypted_password.pdf").open("wb") as f: writer.write(f)
    writer=PdfWriter(); writer.append_pages_from_reader(PdfReader(str(valid))); writer.encrypt("secret")
    with (ROOT/"encrypted_wrong_password.pdf").open("wb") as f: writer.write(f)
if __name__=="__main__": main()
