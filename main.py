from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from uuid import uuid4
import json
import os

app = FastAPI()

# 메모리 기반 유닛 저장소 (임시)
unit_db = {}

# 유닛 데이터 모델
class Unit(BaseModel):
    id: Optional[str] = None
    name: str
    type: str  # actor, director, civilization, developer 등
    syncRate: float
    emotion: Optional[dict] = None
    dialogueSample: Optional[List[str]] = None
    metadata: Optional[dict] = None

# 유닛 등록
@app.post("/unit/register")
def register_unit(unit: Unit):
    unit_id = str(uuid4())
    unit.id = unit_id
    unit_db[unit_id] = unit

    # JSON 파일로 자동 저장
    os.makedirs("units_json", exist_ok=True)
    with open(f"units_json/{unit_id}.json", "w", encoding="utf-8") as f:
        json.dump(unit.dict(), f, ensure_ascii=False, indent=2)

    return {"message": "등록 완료", "id": unit_id}

# 유닛 전체 조회
@app.get("/unit/list")
def list_units():
    return list(unit_db.values())

# 유닛 상세 조회
@app.get("/unit/{unit_id}")
def get_unit(unit_id: str):
    unit = unit_db.get(unit_id)
    if not unit:
        raise HTTPException(status_code=404, detail="유닛을 찾을 수 없습니다.")
    return unit

# 유닛 삭제
@app.delete("/unit/{unit_id}")
def delete_unit(unit_id: str):
    if unit_id not in unit_db:
        raise HTTPException(status_code=404, detail="유닛을 찾을 수 없습니다.")
    del unit_db[unit_id]

    # JSON 파일도 삭제
    json_path = f"units_json/{unit_id}.json"
    if os.path.exists(json_path):
        os.remove(json_path)

    return {"message": "삭제 완료"}