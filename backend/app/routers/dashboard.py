from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from sqlalchemy import func, extract
from app.core.database import get_db
from app.models.models import Vehicle, Driver, DispatchOrder, Expense, MaintenanceRecord, DispatchStatus
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("")
def dashboard(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    total_vehicles = db.query(Vehicle).filter(Vehicle.is_active == True).count()
    available = db.query(Vehicle).filter(Vehicle.status == "available", Vehicle.is_active == True).count()
    on_duty = db.query(Vehicle).filter(Vehicle.status == "on_duty", Vehicle.is_active == True).count()
    in_repair = db.query(Vehicle).filter(Vehicle.status == "in_repair", Vehicle.is_active == True).count()
    total_drivers = db.query(Driver).filter(Driver.is_active == True).count()
    pending = db.query(DispatchOrder).filter(DispatchOrder.status == "pending").count()
    today = datetime.now().replace(hour=0, minute=0, second=0)
    completed_today = db.query(DispatchOrder).filter(DispatchOrder.status == "completed", DispatchOrder.actual_end >= today).count()
    month_start = today.replace(day=1)
    expenses_month = db.query(func.coalesce(func.sum(Expense.amount), 0)).filter(Expense.date >= month_start).scalar()

    # Mileage trend (last 7 days)
    mileage_trend = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_end = day + timedelta(days=1)
        orders = db.query(DispatchOrder).filter(
            DispatchOrder.status == "completed",
            DispatchOrder.actual_end >= day,
            DispatchOrder.actual_end < day_end
        ).all()
        total = sum((o.end_mileage or 0) - (o.start_mileage or 0) for o in orders)
        mileage_trend.append({"date": day.strftime("%m-%d"), "mileage": total})

    # Expense trend (last 6 months)
    expense_trend = []
    for i in range(5, -1, -1):
        m_start = (today.replace(day=1) - timedelta(days=i*30)).replace(day=1)
        m_end = m_start + timedelta(days=32)
        amt = db.query(func.coalesce(func.sum(Expense.amount), 0)).filter(Expense.date >= m_start, Expense.date < m_end).scalar()
        expense_trend.append({"month": m_start.strftime("%Y-%m"), "amount": float(amt or 0)})

    # Upcoming maintenance (7 days)
    warn_date = today + timedelta(days=7)
    upcoming = db.query(MaintenanceRecord).filter(
        MaintenanceRecord.scheduled_date <= warn_date,
        MaintenanceRecord.scheduled_date >= today,
        MaintenanceRecord.status == "scheduled"
    ).order_by(MaintenanceRecord.scheduled_date.asc()).limit(5).all()

    recent_dispatches = db.query(DispatchOrder).order_by(DispatchOrder.created_at.desc()).limit(5).all()

    # Driver workload stats for this month
    now = datetime.now()
    year = now.year
    month = now.month
    driver_workload = db.query(
        Driver.id.label("driver_id"),
        Driver.name.label("driver_name"),
        func.count(DispatchOrder.id).label("completed_orders"),
        func.coalesce(func.sum(DispatchOrder.end_mileage - DispatchOrder.start_mileage), 0).label("total_mileage"),
        func.coalesce(func.sum(DispatchOrder.fuel_amount), 0).label("total_fuel_amount"),
        func.coalesce(func.sum(DispatchOrder.fuel_cost), 0).label("total_fuel_cost")
    ).outerjoin(
        DispatchOrder,
        (DispatchOrder.driver_id == Driver.id) &
        (DispatchOrder.status == DispatchStatus.COMPLETED) &
        (extract('year', DispatchOrder.actual_end) == year) &
        (extract('month', DispatchOrder.actual_end) == month)
    ).filter(
        Driver.is_active == True
    ).group_by(
        Driver.id, Driver.name
    ).order_by(
        func.count(DispatchOrder.id).desc()
    ).limit(5).all()

    top_drivers = []
    for row in driver_workload:
        total_mileage = int(row.total_mileage or 0)
        total_fuel_amount = float(row.total_fuel_amount or 0)
        avg_fuel_consumption = 0.0
        if total_mileage > 0:
            avg_fuel_consumption = round(total_fuel_amount / total_mileage * 100, 2)
        top_drivers.append({
            "driver_id": row.driver_id,
            "driver_name": row.driver_name,
            "completed_orders": row.completed_orders or 0,
            "total_mileage": total_mileage,
            "avg_fuel_consumption": avg_fuel_consumption
        })

    # Summary stats
    month_orders = db.query(func.count(DispatchOrder.id)).filter(
        DispatchOrder.status == DispatchStatus.COMPLETED,
        extract('year', DispatchOrder.actual_end) == year,
        extract('month', DispatchOrder.actual_end) == month
    ).scalar() or 0

    month_mileage = db.query(func.coalesce(func.sum(DispatchOrder.end_mileage - DispatchOrder.start_mileage), 0)).filter(
        DispatchOrder.status == DispatchStatus.COMPLETED,
        extract('year', DispatchOrder.actual_end) == year,
        extract('month', DispatchOrder.actual_end) == month
    ).scalar() or 0

    return {
        "stats": {
            "total_vehicles": total_vehicles,
            "available_vehicles": available,
            "on_duty_vehicles": on_duty,
            "in_repair_vehicles": in_repair,
            "total_drivers": total_drivers,
            "pending_dispatches": pending,
            "completed_dispatches_today": completed_today,
            "total_expenses_this_month": float(expenses_month or 0),
            "completed_dispatches_this_month": int(month_orders),
            "total_mileage_this_month": int(month_mileage),
        },
        "mileage_trend": mileage_trend,
        "expense_trend": expense_trend,
        "upcoming_maintenance": [
            {"vehicle": rec.vehicle, "maintenance_type": rec.maintenance_type, "scheduled_date": rec.scheduled_date, "days_until": max(0, (rec.scheduled_date - datetime.now()).days)}
            for rec in upcoming if rec.scheduled_date
        ],
        "recent_dispatches": recent_dispatches,
        "top_drivers": top_drivers,
    }
