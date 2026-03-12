from django.db import models
from django.contrib.auth.models import User
from .file_size_validation import validate_file_size
from django.contrib.postgres.search import SearchVectorField
from django.contrib.postgres.indexes import GinIndex

from pgvector.django import VectorField, HnswIndex


class Document(models.Model):
    user= models.ForeignKey(User, on_delete= models.CASCADE)
    doc_name= models.CharField(max_length= 100)
    document= models.FileField(upload_to= "documents/", validators= [validate_file_size])
    file_type= models.CharField(max_length= 50)
    uploaded_at= models.DateTimeField(auto_now_add= True)
    status= models.CharField(max_length= 20)
    is_deleted= models.BooleanField(default= False)

    raw_content= models.TextField(null= True, blank= True) # This is for parsed text in from documents.
    
    search_vector= SearchVectorField(null= True)

    class Meta:
        indexes= [
            GinIndex(fields=['search_vector']),
        ]

    def __str__(self):
        return self.doc_name
    

class DocumentChunk(models.Model):
    document= models.ForeignKey('Document', on_delete= models.CASCADE, related_name= 'chunks')

    content= models.TextField()

    embedding= VectorField(dimensions= 384, null= True, blank= True)

    page_number= models.IntegerField(null= True, blank= True)
    chunk_index= models.IntegerField()

    class Meta:
        indexes = [
            # We must use HnswIndex specifically for VectorFields
            HnswIndex(
                name='hnsw_idx', 
                fields=['embedding'], 
                m=16, 
                ef_construction=64, 
                opclasses=['vector_cosine_ops']
            )
        ]