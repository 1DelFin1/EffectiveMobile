from datetime import datetime, timezone

from fastapi import APIRouter, Depends

from app.api.deps import require_permission
from app.schemas import MockDocumentCreateSchema


business_router = APIRouter(prefix="/business", tags=["business-mock"])


@business_router.get(
    "/documents",
    dependencies=[Depends(require_permission("documents", "read"))],
)
async def list_documents():
    return {
        "items": [
            {"id": "doc-001", "title": "Sales plan Q1"},
            {"id": "doc-002", "title": "Onboarding checklist"},
            {"id": "doc-003", "title": "Support SLA"},
        ]
    }


@business_router.post(
    "/documents",
    dependencies=[Depends(require_permission("documents", "create"))],
)
async def create_document(payload: MockDocumentCreateSchema):
    return {
        "id": "doc-created-mock",
        "title": payload.title,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


@business_router.get(
    "/reports",
    dependencies=[Depends(require_permission("reports", "read"))],
)
async def list_reports():
    return {
        "items": [
            {"id": "report-001", "name": "Revenue summary"},
            {"id": "report-002", "name": "Customer churn"},
        ]
    }
