from db.database import SessionLocal
from db.models import Hospital
from app.hospitals import hospitals_df


def load_hospitals_to_db():
    db = SessionLocal()
    if db.query(Hospital).count() == 0:
        for _, h in hospitals_df.iterrows():
            db.add(Hospital(
                hospital_id=h["hospital_id"],
                name=h["name"],
                lat=h["lat"],
                lon=h["lon"]
            ))
        db.commit()

    db.close()
