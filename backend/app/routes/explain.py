"""AI explain endpoint — proxies to an OpenAI-compatible LLM (OpenRouter by default)."""

import logging

from fastapi import APIRouter, HTTPException

from ..llm import LLMError, explain
from ..schemas import ErrorResponse, ExplainRequest, ExplainResponse

logger = logging.getLogger("api_learning_lab.explain")
router = APIRouter(tags=["explain"])


@router.post(
    "/api/explain",
    response_model=ExplainResponse,
    responses={
        401: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        429: {"model": ErrorResponse},
        502: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
        504: {"model": ErrorResponse},
    },
)
def explain_question(body: ExplainRequest) -> ExplainResponse:
    try:
        answer, model_requested = explain(question=body.question)
    except LLMError as exc:
        logger.info(
            "endpoint=explain result=error category=%s status=%s",
            exc.category,
            exc.status_code,
        )
        raise HTTPException(
            status_code=exc.status_code,
            detail={"error": exc.message},
        ) from exc

    return ExplainResponse(answer=answer, model_requested=model_requested)
