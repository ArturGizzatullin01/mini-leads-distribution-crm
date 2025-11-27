from app.routers.operators import router as operators_router
from app.routers.sources import router as sources_router
from app.routers.leads import router as leads_router
from app.routers.contacts import router as contacts_router

__all__ = [
    "operators_router",
    "sources_router",
    "leads_router",
    "contacts_router",
]

