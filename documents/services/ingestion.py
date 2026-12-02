from django.db import transaction

from documents.models import Documentschunk
from documents.services.pdf_loader import extract_pdf_pages
from documents.services.chunking import split_pages_into_chunks

    
def process_document(document):
    
    try:
        # extract pdf text
        pages = extract_pdf_pages(document.file.path)
        
        # divide text into chunks
        
        chunks =split_pages_into_chunks(pages)
        
        chunk_objects = [
            Documentschunk(
                document = document,
                chunk_id = chunk['chunk_id'],
                page_number = chunk['page'],
                text = chunk['text']
            )
            for chunk in chunks
        ]
        
        with transaction.atomic():
            document.document_chunks.all().delete()
            
            Documentschunk.objects.bulk_create(chunk_objects)
            document.total_pages = len(pages)
            document.total_chunks = len(chunks)
            document.processing_status = "completed"
            
            document.save()
            
    except Exception:
        document.processing_status = 'failed'
        document.save(update_fields = ['processing_status'])
        raise
        