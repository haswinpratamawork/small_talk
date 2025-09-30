from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from app.api import routes
from app.engines.bot import Bot
from app.services.asyncdatabase import AsyncDatabaseService
from app.config.config import DB_CONFIG
import uvicorn
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger("main")

bot = None

app = FastAPI(
    title="Produk Feature Service",
    description="BRI Chatbot Service with LLM",
    version="1.0.0"
)
app.include_router(routes.router)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Handle validation errors for incoming requests
    """
    errors = exc.errors()
    error_details = []
    
    for error in errors:
        field = " -> ".join(str(loc) for loc in error["loc"])
        message = error["msg"]
        error_type = error["type"]
        error_details.append({
            "field": field,
            "message": message,
            "type": error_type
        })
    
    logger.warning(f"Validation error on {request.url.path}: {error_details}")
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=jsonable_encoder({
            "status_code": 422,
            "response_message": "validation_error",
            "error_message": "Invalid request data",
            "data": {
                "session_id": "",
                "user_name": "",
                "replies": [
                    "Maaf, format data yang Anda kirim tidak sesuai.",
                    "Mohon periksa kembali data yang Anda kirimkan.",
                    "Silakan hubungi administrator jika masalah berlanjut."
                ]
            },
            "validation_errors": error_details
        })
    )

@app.on_event("startup")
async def startup_event():
    global bot
    try:
        bot = Bot()
        db_service = AsyncDatabaseService(DB_CONFIG)
        # cek koneksi DB
        db_ok = await db_service.check_health()
        if not db_ok:
            raise RuntimeError("Database not ready")

        # cek LLM service dengan request dummy
        test_msg = [{"role": "user", "content": "ping"}]
        _ = await bot.llm_client.async_create_response(
            messages=test_msg,
            sampling_params={"max_tokens": 5},
        )

        logger.info("✅ Startup check passed: DB & LLM ready")
    except Exception as e:
        logger.error(f"❌ Startup check failed: {e}")
        bot = None

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("🛑 Shutting down services...")

@app.get("/health")
async def health_check():
    db_status = False
    if bot:
        try:
            db_service = AsyncDatabaseService(DB_CONFIG)
            db_status = await db_service.check_health()
        except Exception as e:
            logger.warning(f"DB health check failed: {e}")

    status = "healthy" if bot and db_status else "unhealthy"
    logger.info(f"Health check → status={status}, db={db_status}")
    return {
        "status": status,
        "db": db_status,
    }

# start
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)