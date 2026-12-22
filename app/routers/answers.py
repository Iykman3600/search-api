from fastapi import APIRouter, HTTPException, status

from app.database import SessionDep
from app.dependencies import AnswerServiceDep
from app.errors import ClientNotFoundError, GenerationError
from app.schemas import Answer, AnswerRequest

router = APIRouter(tags=["answers"])


@router.post(
    "/answers",
    description="Answers a question from the stored documents only, citing them as [1], [2]. "
    "With client_id, only that client's documents are used. If they don't contain the answer, "
    "answered is false.",
    responses={
        status.HTTP_404_NOT_FOUND: {"description": "Client not found"},
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Language model unavailable"},
    },
)
def create_answer(payload: AnswerRequest, service: AnswerServiceDep, session: SessionDep) -> Answer:
    try:
        return service.answer(session, payload.question, payload.client_id)
    except ClientNotFoundError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except GenerationError as error:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The language model is unavailable. Try again later.",
        ) from error
