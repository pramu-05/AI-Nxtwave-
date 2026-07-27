from fastapi import FastAPI
from routes.document_routes import router as document_router
from routes.search_routes import router as search_router
from routes.analysis_routes import router as analysis_router
from routes.analytics_routes import router as analytics_router

app = FastAPI(title="AI Research & Knowledge Assistant", version="1.0.0")

app.include_router(document_router)
app.include_router(search_router)
app.include_router(analysis_router)
app.include_router(analytics_router)

@app.get("/")
def health_check():
    return {"status": "ok", "service": "AI Research & Knowledge Assistant"}
