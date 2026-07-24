"""Aggregates all v1 REST routers into a single APIRouter, mounted once in main.py."""

from fastapi import APIRouter

from app.api.v1.routes import auth, cameras, export, history, live, reports, settings, stats, system, violations

api_v1_router = APIRouter()

api_v1_router.include_router(auth.router)
api_v1_router.include_router(live.router)
api_v1_router.include_router(violations.router)
api_v1_router.include_router(history.router)
api_v1_router.include_router(stats.router)
api_v1_router.include_router(cameras.router)
api_v1_router.include_router(system.router)
api_v1_router.include_router(settings.router)
api_v1_router.include_router(reports.router)
api_v1_router.include_router(export.router)
