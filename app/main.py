from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from db.database import engine
from db.models import Base

from app.schemas import DelayRequest, DelayResponse
from app.predictor import predict_delay
from app.geo import is_within_bengaluru
from app.recommender import recommend_hospital
from app.hospitals import hospitals_df
from app.schemas import RecommendRequest, RecommendResponse
from app.hospitals_db_loader import load_hospitals_to_db
from db.database import SessionLocal
from db.models import PredictionLog, HospitalRanking
import uuid


app = FastAPI(title="Ambulance Delay Prediction API")

# ✅ Initialize database tables
Base.metadata.create_all(bind=engine)
load_hospitals_to_db()


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://medroute-beryl.vercel.app",
        "https://ambulance-delay-frontend.onrender.com"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def health_check():
    return {"status": "API is running"}


@app.post("/predict-delay", response_model=DelayResponse)
def predict(request: DelayRequest):
    delay = predict_delay(
        distance_km=request.distance_km,
        hour=request.hour,
        is_weekend=request.is_weekend
    )
    return {"predicted_delay": delay}



@app.get("/hospitals")
def get_hospitals():
    return hospitals_df[
        ["hospital_id", "name", "lat", "lon"]
    ].to_dict(orient="records")

@app.post("/recommend-hospital", response_model=RecommendResponse)
def recommend(req: RecommendRequest):

    if not is_within_bengaluru(req.lat, req.lon):
        return {
            "hospital_name": "N/A",
            "eta_minutes": -1,
            "predicted_delay": -1,
            "distance_km": -1,
            "traffic_level": -1
        }

    best, all_results = recommend_hospital(
        req.lat,
        req.lon,
        req.hour,
        req.is_weekend
    )

    db = SessionLocal()
    request_id = str(uuid.uuid4())

    print("🔥 INSERTING TO DB", request_id)

    db.add(PredictionLog(
        request_id=request_id,
        pickup_lat=req.lat,
        pickup_lon=req.lon,
        hour=req.hour,
        is_weekend=req.is_weekend,
        distance_km=best["distance_km"],
        traffic_level=best["traffic_level"],
        predicted_delay=best["predicted_delay"],
        eta_minutes=best["eta_minutes"],
        recommended_hospital_id=best["hospital_id"],
        model_version="rf_v1"
    ))

    for rank, h in enumerate(all_results, start=1):
        db.add(HospitalRanking(
            request_id=request_id,
            hospital_id=h["hospital_id"],
            distance_km=h["distance_km"],
            predicted_delay=h["predicted_delay"],
            eta_minutes=h["eta_minutes"],
            traffic_level=h["traffic_level"],
            rank=rank
        ))

    db.commit()
    print("✅ DB COMMIT DONE")
    db.close()


    return {
        "hospital_name": best["hospital_name"],
        "eta_minutes": best["eta_minutes"],
        "predicted_delay": best["predicted_delay"],
        "distance_km": best["distance_km"],
        "traffic_level": best["traffic_level"]
    }

