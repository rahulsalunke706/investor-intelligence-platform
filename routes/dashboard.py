from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

from database.get_metrics import get_metrics

router = APIRouter()

templates = Jinja2Templates(
    directory="templates"
)


@router.get("/")
def dashboard(request: Request):

    metrics = get_metrics()

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "metrics": metrics,
            "total_companies": len(metrics),
            "total_reports": len(metrics)
        }
    )