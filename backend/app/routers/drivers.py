from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from typing import List, Optional
from datetime import datetime
from io import StringIO
import csv
from app.core.database import get_db
from app.models.models import Driver, DispatchOrder, DispatchStatus
from app.schemas.schemas import DriverOut, DriverCreate, DriverWorkloadStats
from app.routers.auth import get_current_user, require_role

router = APIRouter()

@router.get("", response_model=List[DriverOut])
def list_drivers(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return db.query(Driver).filter(Driver.is_active == True).all()

@router.post("", response_model=DriverOut)
def create_driver(data: DriverCreate, db: Session = Depends(get_db), _: Driver = require_role("admin", "dispatcher")):
    if data.license_no and db.query(Driver).filter(Driver.license_no == data.license_no).first():
        raise HTTPException(status_code=400, detail="驾驶证号已存在")
    d = Driver(**data.dict()); db.add(d); db.commit(); db.refresh(d); return d

@router.put("/{did}", response_model=DriverOut)
def update_driver(did: int, data: DriverCreate, db: Session = Depends(get_db), _: Driver = require_role("admin", "dispatcher")):
    d = db.query(Driver).filter(Driver.id == did).first()
    if not d: raise HTTPException(status_code=404, detail="司机不存在")
    for k, val in data.dict().items(): setattr(d, k, val)
    db.commit(); db.refresh(d); return d

@router.delete("/{did}")
def delete_driver(did: int, db: Session = Depends(get_db), _: Driver = require_role("admin")):
    d = db.query(Driver).filter(Driver.id == did).first()
    if not d: raise HTTPException(status_code=404, detail="司机不存在")
    d.is_active = False; db.commit()
    return {"message": "司机已禁用"}

@router.get("/workload/stats", response_model=List[DriverWorkloadStats])
def get_driver_workload_stats(
    year: Optional[int] = Query(None, description="年份，如 2024"),
    month: Optional[int] = Query(None, description="月份，1-12"),
    driver_id: Optional[int] = Query(None, description="司机ID"),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    now = datetime.now()
    if year is None:
        year = now.year
    if month is None:
        month = now.month

    query = db.query(
        Driver.id.label("driver_id"),
        Driver.name.label("driver_name"),
        Driver.phone.label("driver_phone"),
        Driver.safety_score.label("safety_score"),
        func.count(DispatchOrder.id).label("completed_orders"),
        func.coalesce(func.sum(DispatchOrder.end_mileage - DispatchOrder.start_mileage), 0).label("total_mileage"),
        func.coalesce(func.sum(DispatchOrder.fuel_amount), 0).label("total_fuel_amount"),
        func.coalesce(func.sum(DispatchOrder.fuel_cost), 0).label("total_fuel_cost"),
        func.literal(f"{year}-{month:02d}").label("month")
    ).outerjoin(
        DispatchOrder,
        (DispatchOrder.driver_id == Driver.id) &
        (DispatchOrder.status == DispatchStatus.COMPLETED) &
        (extract('year', DispatchOrder.actual_end) == year) &
        (extract('month', DispatchOrder.actual_end) == month)
    ).filter(
        Driver.is_active == True
    )

    if driver_id:
        query = query.filter(Driver.id == driver_id)

    results = query.group_by(
        Driver.id, Driver.name, Driver.phone, Driver.safety_score
    ).order_by(
        func.count(DispatchOrder.id).desc()
    ).all()

    stats_list = []
    for row in results:
        total_mileage = int(row.total_mileage or 0)
        total_fuel_amount = float(row.total_fuel_amount or 0)
        total_fuel_cost = float(row.total_fuel_cost or 0)
        avg_fuel_consumption = 0.0
        if total_mileage > 0:
            avg_fuel_consumption = round(total_fuel_amount / total_mileage * 100, 2)

        stats_list.append(DriverWorkloadStats(
            driver_id=row.driver_id,
            driver_name=row.driver_name,
            driver_phone=row.driver_phone,
            completed_orders=row.completed_orders or 0,
            total_mileage=total_mileage,
            total_fuel_amount=total_fuel_amount,
            total_fuel_cost=total_fuel_cost,
            avg_fuel_consumption=avg_fuel_consumption,
            safety_score=row.safety_score or 0,
            month=row.month
        ))

    return stats_list

@router.get("/workload/export")
def export_driver_workload(
    year: Optional[int] = Query(None, description="年份，如 2024"),
    month: Optional[int] = Query(None, description="月份，1-12"),
    driver_id: Optional[int] = Query(None, description="司机ID"),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    stats = get_driver_workload_stats(year=year, month=month, driver_id=driver_id, db=db, current_user=current_user)

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "司机ID", "司机姓名", "联系电话", "完成单数",
        "总里程(公里)", "总加油量(升)", "总油费(元)", "平均油耗(升/百公里)", "安全评分", "统计月份"
    ])

    for s in stats:
        writer.writerow([
            s.driver_id,
            s.driver_name,
            s.driver_phone or "-",
            s.completed_orders,
            s.total_mileage,
            round(float(s.total_fuel_amount), 2),
            round(float(s.total_fuel_cost), 2),
            round(float(s.avg_fuel_consumption), 2),
            s.safety_score,
            s.month
        ])

    output.seek(0)
    filename = f"driver_workload_{year or 'all'}_{month or 'all'}.csv"

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv; charset=utf-8-sig",
        headers={
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )
