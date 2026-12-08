from fastapi import APIRouter

from app.api.v1 import (
    approvals,
    audit_reports,
    auth,
    dashboard,
    data_center,
    economics,
    experiments,
    models_aam,
    predictions,
    regimes,
    system,
    warnings,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(dashboard.router)
api_router.include_router(data_center.router)
api_router.include_router(economics.router)
api_router.include_router(regimes.router)
api_router.include_router(models_aam.router)
api_router.include_router(predictions.router)
api_router.include_router(warnings.router)
api_router.include_router(experiments.router)
api_router.include_router(approvals.router)
api_router.include_router(audit_reports.router)
api_router.include_router(system.router)
