from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class Document(BaseModel):
    id: str
    name: str
    modified_time: str

class DocumentContent(BaseModel):
    id: str
    name: str
    content: str
