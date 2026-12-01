"""Vistas MVC estandarizadas para respuestas JSON uniformes."""

from typing import Any, Dict, Optional

from fastapi.responses import JSONResponse


class ApiResponseView:
    @staticmethod
    def ok(data: Any, meta: Optional[Dict[str, Any]] = None, status_code: int = 200) -> JSONResponse:
        body: Dict[str, Any] = {"success": True, "data": data}
        if meta is not None:
            body["meta"] = meta
        return JSONResponse(status_code=status_code, content=body)

    @staticmethod
    def error(message: str, code: str = "ERROR", status_code: int = 400) -> JSONResponse:
        return JSONResponse(
            status_code=status_code,
            content={"success": False, "error": {"code": code, "message": message}},
        )

