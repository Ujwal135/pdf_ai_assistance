from rest_framework import serializers

from rest_framework import serializers
from documents.models import Document


class DocumentUploadSerializer(serializers.ModelSerializer):

    class Meta:
        model = Document
        fields = ["id", "title", "file"]

    def validate_file(self, file):

        if not file.name.lower().endswith(".pdf"):
            raise serializers.ValidationError(
                "Only PDF files are allowed."
            )

        # Verify PDF file signature
        file_signature = file.read(5)
        file.seek(0)

        if file_signature != b"%PDF-":
            raise serializers.ValidationError(
                "Invalid PDF file."
            )

        return file


class DocumentListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Document
        fields = [
            "id",
            "title",
            "file",
            "uploaded_at",
            "processing_status",
            "indexing_status",
            "total_pages",
            "total_chunks"
        ]
