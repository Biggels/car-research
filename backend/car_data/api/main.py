from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import Engine
from sqlalchemy.orm import sessionmaker
from car_data.db.database import get_engine
from car_data.api.routes import vehicles, compare, stats
from car_data.api import deps


def create_app(engine: Engine = None) -> FastAPI:
    if engine is None:
        engine = get_engine()

    SessionLocal = sessionmaker(bind=engine)
    deps.set_session_factory(SessionLocal)

    app = FastAPI(title="Car Research API")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173"],  # Vite dev server
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # compare must come before vehicles because /vehicles/{id} would match /vehicles/compare
    app.include_router(compare.router)
    app.include_router(vehicles.router)
    app.include_router(stats.router)

    return app


app = create_app()
