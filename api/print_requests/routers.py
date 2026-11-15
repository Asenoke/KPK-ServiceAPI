import mimetypes
import urllib.parse
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from typing import List, Optional

from api.db import SessionDep
from api.db.models import PrintRequest, PrintStatus, User
from api.dependecies.current_user import current_user
from api.dependecies.current_admin import current_admin
from api.s3.s3 import s3_storage
from api.print_requests.models import PrintRequestResponse
from api.utils.file_parser import get_pages_count
from config import settings

router = APIRouter(prefix="/print-requests", tags=["Print Requests"])


# Ручка создания заявки
@router.post("", response_model=PrintRequestResponse, status_code=status.HTTP_201_CREATED)
async def create_print_request(
        session: SessionDep,
        file: UploadFile = File(...),
        is_color: bool = Form(False),
        is_duplex: bool = Form(False),
        copies: int = Form(1),
        comment: str = Form(None),
        current_user: User = Depends(current_user)
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Файл не выбран")

    ext = file.filename.split(".")[-1].lower()
    if ext not in ["pdf", "docx"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Разрешены только файлы форматов PDF и DOCX"
        )

    content = await file.read()
    pages = get_pages_count(content, file.filename)

    actual_sheets = pages if not is_duplex else (pages + 1) // 2
    total_price = actual_sheets * copies * settings.PRINT_PRICE_PER_PAGE

    # Возвращаем указатель в начало файла для последующей загрузки в S3
    await file.seek(0)
    s3_key = await s3_storage.upload_file(file)

    new_request = PrintRequest(
        user_id=current_user.id,
        file_name=file.filename,
        file_uri=s3_key,
        is_color=is_color,
        is_duplex=is_duplex,
        copies=copies,
        pages_count=pages,
        price=total_price,
        comment=comment,
        status=PrintStatus.PROCESSING
    )

    session.add(new_request)
    await session.commit()
    await session.refresh(new_request)

    return new_request


# Ручка получения заявок пользователя
@router.get("/my", response_model=List[PrintRequestResponse])
async def get_my_requests(
        session: SessionDep,
        current_user: User = Depends(current_user)
):
    query = (
        select(PrintRequest)
        .where(PrintRequest.user_id == current_user.id)
        .order_by(PrintRequest.created_at.desc())
    )
    result = await session.execute(query)
    return result.scalars().all()


# Ручка получения всех заявок (с фильтрацией и сортировкой)
@router.get("/all", response_model=List[PrintRequestResponse])
async def get_all_requests(
        session: SessionDep,
        admin: User = Depends(current_admin),
        status_filter: Optional[PrintStatus] = None,
        order_by_oldest: bool = False
):
    query = select(PrintRequest)

    if status_filter:
        query = query.where(PrintRequest.status == status_filter)

    if order_by_oldest:
        query = query.order_by(PrintRequest.created_at.asc())
    else:
        query = query.order_by(PrintRequest.created_at.desc())

    result = await session.execute(query)
    return result.scalars().all()


# Ручка получения конкретной заявки по ID
@router.get("/{request_id}", response_model=PrintRequestResponse)
async def get_request_by_id(
        request_id: int,
        session: SessionDep,
        current_user: User = Depends(current_user)  # Доступна и юзеру, и админу
):
    req = await session.get(PrintRequest, request_id)

    if not req:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Заявка не найдена"
        )

    # Проверка безопасности: если это обычный юзер, он может смотреть только СВОИ заявки
    if current_user.role != "ADMIN" and req.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="У вас нет прав для просмотра этой заявки"
        )

    return req

# Ручка скачивания файла из хранилища
@router.get("/{request_id}/download")
async def download_file(
        request_id: int,
        session: SessionDep,
        admin: User = Depends(current_admin)
):
    req = await session.get(PrintRequest, request_id)
    if not req:
        raise HTTPException(status_code=404, detail="Заявка не найдена")

    mime_type, _ = mimetypes.guess_type(req.file_name)
    if not mime_type:
        mime_type = 'application/octet-stream'
    safe_filename = urllib.parse.quote(req.file_name)

    async def iter_s3_file():
        try:
            async with s3_storage.get_client() as client:
                s3_response = await client.get_object(
                    Bucket=s3_storage.bucket_name,
                    Key=req.file_uri
                )
                async for chunk in s3_response['Body'].iter_chunks(chunk_size=1024 * 1024):
                    yield chunk
        except Exception as e:
            print(f"Ошибка при стриминге файла {req.file_uri}: {e}")

    return StreamingResponse(
        iter_s3_file(),
        media_type=mime_type,
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{safe_filename}"
        }
    )


# Ручка для изменения статуса заявки
@router.patch("/{request_id}/status", response_model=PrintRequestResponse)
async def update_request_status(
        request_id: int,
        new_status: PrintStatus,
        session: SessionDep,
        admin: User = Depends(current_admin)
):
    req = await session.get(PrintRequest, request_id)
    if not req:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Заявка не найдена"
        )

    if req.status == PrintStatus.DONE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Заявка уже завершена"
        )

    req.status = new_status
    await session.commit()
    await session.refresh(req)

    return req