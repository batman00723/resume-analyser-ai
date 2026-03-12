from ninja_extra import ControllerBase, api_controller, http_get, http_post, http_delete
from .schemas import DocumentIn, DocumentOut, UserOut
from .models import Document, DocumentChunk
from ninja.pagination import paginate
from ninja.errors import HttpError
from django.shortcuts import get_object_or_404
from ninja_extra.permissions import IsAuthenticated
from django.db import transaction
from ninja import File, UploadedFile, Form
from .file_size_validation import validate_file_size
from .permissions import IsAdminOrOwner, IsAdmin
from .file_type_validator import detect_file_type
from ninja_extra.throttling import throttle, UserRateThrottle, AnonRateThrottle
from .utils import extract_content
from .tasks import process_document_parsing

from .services.embedding_services import EmbeddingService
from pgvector.django import CosineDistance
from django.contrib.postgres.search import SearchQuery, SearchRank
from .services.llm_service import LLMService
                            
@api_controller("/documents", tags= ['docs'], permissions= [IsAuthenticated], throttle= [UserRateThrottle()])
class DocumentController(ControllerBase):
    
    @http_post("/", response= DocumentOut)
    def upload_docs(self, request, data: Form[DocumentIn], docs: File[UploadedFile]):

        file_type_val= detect_file_type(docs)

        with transaction.atomic():
            payload= data.model_dump()

            document_orm= Document.objects.create(user= request.user,
                                                   status= "UPLOADED",
                                                   document= docs,
                                                   file_type= file_type_val,
                                                   **payload)
            
        process_document_parsing.delay(document_orm.id)

        return document_orm
    

    @http_get("/{doc_id}/status", response= {200: dict})
    def get_parsing_status(self, request, doc_id: int):
        document= get_object_or_404(Document, id= doc_id, user= request.user)

        return {
            "id": document.id,
            "status": document.status,
            "file_name": document.document.name,
            "is_complete": document.status in ["PARSED", "FAILED"]
        }
    

    @http_get("/search/", response= list[DocumentOut], permissions= [IsAdminOrOwner])
    def search_resume(self, request, search: str):
        query= SearchQuery(search)
        queryset= Document.objects.filter(
            is_deleted= False,
            search_vector= query  # this uses our GIN index
        ).annotate(
            rank= SearchRank('search_vector', query)
        ).order_by('-rank') # Highest rank first

        return queryset



    @http_get("/all_docs/", response= list[DocumentOut], permissions= [IsAdmin])
    @paginate
    def get_docs(self, request, q: str):
        queryset= Document.objects.filter(raw_content__icontains= q, is_deleted= False)

        return queryset

    @http_get("/my-docs/{doc_id}/", permissions= [IsAdminOrOwner], response= DocumentOut)
    def get_my_docs(self, request, doc_id: int):
        document= get_object_or_404(Document, id= doc_id, is_deleted= False)
        return document
    
    @http_delete("/delete_user/{doc_id}/", permissions= [IsAdmin])
    def delete_docs(self, request, doc_id: int):
        document= get_object_or_404(Document, id= doc_id)
        document.is_deleted= True
        document.save()
        return {
            "message": f"Document of doc_id {document.id} of User {document.user.username} id deleted Successfully!"
        }


    @http_get("/search-resume/{doc_id}") 
    def search_resume(self, request, doc_id:int, query: str):
        embedder= EmbeddingService()
        query_vector= embedder.get_embedding(query)
        top_chunks= DocumentChunk.objects.filter(document_id= doc_id).annotate(
            distance= CosineDistance('embedding', query_vector)
        ).order_by('distance')[:3]

        llm= LLMService()
        answer= llm.generate_answer(query, top_chunks)

        return {
            "answer": answer
        }