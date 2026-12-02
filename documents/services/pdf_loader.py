# cspell:ignore fitz
import pymupdf

def extract_pdf_pages(pdf_path):
    
    pages = []
    
    pdf = pymupdf.open(pdf_path)
    
    for page_number,page in enumerate(pdf,start=1):
        text = page.get_text("text")
        
        pages.append({
            'page':page_number,
            'text':text.strip()
        })
        
    pdf.close()
    
    return pages

