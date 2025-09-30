import logging
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from .models import RequestBody, ResponseBody, ResponseData

from app.services.asyncdatabase import AsyncDatabaseService
from app.engines.bot import Bot
from app.config.config import  DB_CONFIG

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()
db_service = AsyncDatabaseService(DB_CONFIG)

try:
    bot = Bot()
except Exception as e:
    logger.error(f"Failed to initialize bot: {e}")
    bot = None

@router.post("/v1/api/chat/generate", response_model=ResponseBody)
async def small_talk(request: RequestBody):
    try:
        if bot is None:
            raise SystemError(status_code=500, detail="Service unavailable - bot not initialized")
        
        fitur = await db_service.search(request.product_key)
        if not fitur:
            raise HTTPException(status_code=404, detail=f"Product not found: {request.product_key}")
        if isinstance(fitur, list):
            if len(fitur) == 0:
                raise HTTPException(status_code=404, detail=f"Product not found: {request.product_key}")
            fitur = fitur[0]

        replies = await bot.generate_multiple_responses(
            user_name=request.user_name,
            chat_history=request.chat_history,
            user_message=request.user_message,
            user_state=request.user_state,
            user_segment=request.segment_key,
            product_type=request.product_key,
            product_segment=fitur.get('jenis_produk'),
            product_knowledge={"definis produk": fitur.get('definisi'),
                               "syarat pembukaan": fitur.get("syarat_pembukaan"),
                               "syarat pencairan penutupan": fitur.get("syarat_pencairan_penutupan"),
                               "bunga": fitur.get("bunga"),
                               "fitur": fitur.get("fitur"),
                               "limit": fitur.get("fiture"),
                               "biaya": fitur.get("biaya"),
            }
        )

        data = ResponseData(
            session_id=request.session_id,
            user_name=request.user_name,
            replies=replies,
        )
        return JSONResponse(
            status_code=200,
            content = jsonable_encoder(
                ResponseBody(
                    status_code=200,
                    response_message="success",
                    error_message=None,
                    data=data
                )
            )
            
        )
    
    except HTTPException as http_exc:
        logger.error(f"HTTP error in small_talk endpoint: {http_exc.detail}")
        return JSONResponse(
            status_code=http_exc.status_code,
            content=jsonable_encoder(
                ResponseBody(
                    status_code=http_exc.status_code,
                    response_message="failed",
                    error_message=http_exc.detail,
                    data=ResponseData(
                        session_id=request.session_id,
                        user_name=request.user_name,
                        replies=[f"Maaf Pak/Ibu {request.user_name}, produk '{request.product_key}' tidak ditemukan.",
                                f"Produk '{request.product_key}' belum terdaftar dalam sistem, Pak/Ibu {request.user_name}.",
                                f"Sepertinya produk '{request.product_key}' tidak tersedia, Pak/Ibu {request.user_name}"
                                ],
                    )
                )
            )
        )
    
    except Exception as e:
        logger.error(f"Unexpected error in small_talk endpoint: {str(e)}")
        return JSONResponse(
            status_code=500,
            content=jsonable_encoder(
                ResponseBody(
                    status_code=500,
                    response_message="failed",
                    error_message=str(e),
                    data=ResponseData(
                        session_id=request.session_id,
                        user_name=request.user_name,
                        replies=[
                            f"Maaf Pak/Ibu {request.user_name}, ada kendala teknis. Mohon coba lagi.",
                            f"Sistem sedang mengalami gangguan Pak/Ibu {request.user_name}. Silakan coba beberapa saat lagi.",
                            f"Maaf atas ketidaknyamanannya Pak/Ibu {request.user_name}. Tim teknis sedang menangani masalah ini."

                        ],
                        safety_flags=None
                    )
                )
            )
        )