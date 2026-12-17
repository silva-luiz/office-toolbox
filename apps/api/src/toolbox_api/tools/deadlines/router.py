"""HTTP endpoints of the deadline tool."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from toolbox_api.admin_auth import require_admin
from toolbox_api.db import get_session
from toolbox_api.tools.deadlines import repository
from toolbox_api.tools.deadlines.calculator import compute_deadline
from toolbox_api.tools.deadlines.schemas import (
    CalculateRequest,
    CalculateResponse,
    HolidayIn,
    HolidayOut,
    SkippedDayOut,
)

SessionDep = Annotated[Session, Depends(get_session)]

router = APIRouter()
admin_router = APIRouter(dependencies=[Depends(require_admin)])


@router.post("/calculate")
def calculate(body: CalculateRequest, session: SessionDep) -> CalculateResponse:
    holidays = repository.holidays_for_year_factory(
        session, body.uf, body.city, body.include_optional
    )
    result = compute_deadline(
        body.start_date, body.days, body.mode, holidays, include_start=body.include_start
    )
    return CalculateResponse(
        end_date=result.end_date,
        skipped=[SkippedDayOut(date=s.day, reason=s.reason) for s in result.skipped],
    )


@admin_router.get("/holidays")
def list_holidays(
    session: SessionDep,
    uf: Annotated[str, Query(max_length=2)],
    city: Annotated[str | None, Query(max_length=120)] = None,
) -> list[HolidayOut]:
    try:
        holidays = repository.list_regional(session, uf, city)
    except ValueError as error:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(error)) from None
    return [HolidayOut.model_validate(h) for h in holidays]


@admin_router.post("/holidays", status_code=status.HTTP_201_CREATED)
def add_holiday(body: HolidayIn, session: SessionDep) -> HolidayOut:
    try:
        holiday = repository.add_city_holiday(
            session, body.uf, body.city, body.month, body.day, body.name, body.year
        )
    except ValueError as error:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(error)) from None
    session.commit()
    return HolidayOut.model_validate(holiday)


@admin_router.delete("/holidays/{holiday_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_holiday(holiday_id: int, session: SessionDep) -> Response:
    if not repository.delete_holiday(session, holiday_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Feriado municipal não encontrado")
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
