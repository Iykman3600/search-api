from fastapi import APIRouter, HTTPException, status

from app.database import SessionDep
from app.dependencies import ClientServiceDep
from app.errors import EmailAlreadyExistsError
from app.schemas import ClientCreate, ClientRead

router = APIRouter(prefix="/clients", tags=["clients"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    responses={status.HTTP_409_CONFLICT: {"description": "Email already registered"}},
)
def create_client(
    payload: ClientCreate, service: ClientServiceDep, session: SessionDep
) -> ClientRead:
    try:
        client = service.create(session, payload)
    except EmailAlreadyExistsError as error:
        raise HTTPException(status.HTTP_409_CONFLICT, detail=str(error)) from error
    return ClientRead.model_validate(client)
