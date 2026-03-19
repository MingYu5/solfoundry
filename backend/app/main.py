from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import bounties

app = FastAPI(title="SolFoundry API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(bounties.router, prefix="/bounties", tags=["bounties"])

@app.get("/")
def root():
    return {"message": "SolFoundry API", "version": "1.0.0"}

@app.get("/health")
def health():
    return {"status": "healthy"}
