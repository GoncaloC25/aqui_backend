import json
import uuid
from pathlib import Path

from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models import Marker


def import_geojson(path: str) -> int:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"GeoJSON not found: {p.resolve()}")

    data = json.loads(p.read_text(encoding="utf-8"))
    features = data.get("features", [])

    db: Session = SessionLocal()
    inserted = 0

    try:
        for feat in features:
            props = feat.get("properties") or {}
            geom = feat.get("geometry") or {}
            coords = (geom.get("coordinates") or [])

            # Expect [lon, lat]
            if len(coords) < 2:
                continue

            name = props.get("name")
            mtype = props.get("type")
            if not name or not mtype:
                continue

            lon = float(coords[0])
            lat = float(coords[1])

            # Optional: avoid duplicates by (name, type, lat, lon)
            exists = (
                db.query(Marker)
                .filter(
                    Marker.name == str(name),
                    Marker.type == str(mtype),
                    Marker.latitude == lat,
                    Marker.longitude == lon,
                )
                .first()
            )
            if exists:
                continue

            db.add(
                Marker(
                    id=str(uuid.uuid4()),
                    name=str(name),
                    type=str(mtype),
                    latitude=lat,
                    longitude=lon,
                )
            )
            inserted += 1

        db.commit()
        return inserted
    finally:
        db.close()


if __name__ == "__main__":
    # Update the path to where your geojson is
    GEOJSON_PATH = "markers.geojson"
    n = import_geojson(GEOJSON_PATH)
    print(f"Imported {n} markers.")
