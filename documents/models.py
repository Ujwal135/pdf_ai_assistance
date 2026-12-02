from django.db import models

# Create your models here.

from django.db import models


class Document(models.Model):

    title = models.CharField(max_length=255)

    file = models.FileField(upload_to='pdfs/')

    uploaded_at = models.DateTimeField(auto_now_add=True)

    processing_status = models.CharField(
        max_length=20,
        default='pending'
    )
    indexing_status = models.CharField(
    max_length=20,
    default='pending'
    )

    total_pages = models.IntegerField(default=0)

    total_chunks = models.IntegerField(default=0)

    

    def __str__(self):
        return self.title
    
    

class Documentschunk(models.Model):
    
    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name="document_chunks"
    )

    chunk_id = models.IntegerField()

    page_number = models.IntegerField()

    text = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.document.title} - Chunk {self.chunk_id}"
