from celery import shared_task
from .models import Document
from .utils import extract_content

from django.contrib.postgres.search import SearchVector

from .models import Document, DocumentChunk
from .services.chunking_services import ChunkingService
from .services.embedding_services import EmbeddingService

@shared_task
def process_document_parsing(doc_id):
    try:
        document= Document.objects.get(id= doc_id)

        document.status= "PROCESSING"
        document.save()

        text= extract_content(document.document.path, document.file_type)

        if text: 
            document.raw_content= text
            document.save()

            document.search_vector= SearchVector('raw_content')
            document.status= "PARSED"
            document.save()

            chunker= ChunkingService()
            embedder= EmbeddingService()

            text_chunks= chunker.chunk_text(text)
            for index, text_slice in enumerate(text_chunks):
                vector_math= embedder.get_embedding(text_slice)

                DocumentChunk.objects.create(
                    document= document,
                    content= text_slice,
                    embedding= vector_math,
                    chunk_index= index
                )
            document.status= "COMPLETED"
            doc.save()

        else:
            document.status= "FAILED"
            document.save()
            return f"Can't parse document of doc id {doc_id}!"
        

    except Document.DoesNotExist:
        return f"Document {doc_id} not found."                                 