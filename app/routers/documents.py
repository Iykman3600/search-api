import uuid

from fastapi import APIRouter, HTTPException, status

from app.database import SessionDep
from app.dependencies import DocumentServiceDep
from app.errors import ClientNotFoundError
from app.schemas import DocumentCreate, DocumentRead

router = APIRouter(prefix="/clients/{id}/documents", tags=["documents"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    responses={status.HTTP_404_NOT_FOUND: {"description": "Client not found"}},
)
def create_document(
    id: uuid.UUID,
    payload: DocumentCreate,
    service: DocumentServiceDep,
    session: SessionDep,
) -> DocumentRead:
    try:
        document = service.create(session, id, payload)
    except ClientNotFoundError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    return DocumentRead.model_validate(document)
