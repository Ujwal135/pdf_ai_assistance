
from django.urls import path
from documents.views import DocumentListUploadAPIView

urlpatterns = [
    path(
        "",
        DocumentListUploadAPIView.as_view(),
        name="document-list-upload"
    ),
]
