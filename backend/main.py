from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import webhooks, efficiency, weights
from app.core.database import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI(title="研发效能统计系统", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(webhooks.router, prefix="/api/webhooks", tags=["webhooks"])
app.include_router(efficiency.router, prefix="/api/efficiency", tags=["efficiency"])
app.include_router(weights.router, prefix="/api/weights", tags=["weights"])


@app.get("/")
def root():
    return {"message": "研发效能统计系统 API"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
