from django.shortcuts import render

# Create your views here.

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser

from documents.models import Document
from documents.serializers import (
    DocumentUploadSerializer,
    DocumentListSerializer
)

from documents.services.ingestion import process_document
from chatbot.services.indexing import IndexingService


class DocumentListUploadAPIView(APIView):

    parser_classes = [MultiPartParser, FormParser]

    # Get all documents
    def get(self, request):

        documents = Document.objects.all().order_by("-uploaded_at")

        serializer = DocumentListSerializer(
            documents,
            many=True,
            context={"request": request}
        )

        return Response(serializer.data)

    # Upload and process PDF
    def post(self, request):

        serializer = DocumentUploadSerializer(
            data=request.data
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        document = serializer.save()

        try:

            # Extract PDF text and create chunks
            process_document(document)

            # Generate embeddings and store in FAISS
            indexing_service = IndexingService()
            indexing_service.index_document(document)

            document.refresh_from_db()

            response_serializer = DocumentListSerializer(
                document,
                context={"request": request}
            )

            return Response(
                {
                    "message": "PDF uploaded, processed and indexed successfully.",
                    "document": response_serializer.data
                },
                status=status.HTTP_201_CREATED
            )

        except Exception:

            document.refresh_from_db()

            return Response(
                {
                    "error": "PDF processing or indexing failed.",
                    "document": DocumentListSerializer(
                        document,
                        context={"request": request}
                    ).data
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
