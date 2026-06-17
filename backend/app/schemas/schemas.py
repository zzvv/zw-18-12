from pydantic import BaseModel, field_validator
from typing import Optional, List
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

MONEY_MIN = Decimal("0")
MONEY_MAX = Decimal("9999999.99")
FUEL_AMOUNT_MAX = Decimal("9999.99")
MILEAGE_MIN = 0
MILEAGE_MAX = 9999999

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class LoginForm(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    id: int
    username: str
    real_name: Optional[str] = None
    phone: Optional[str] = None
    role: str
    is_active: bool

    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    username: str
    password: str
    real_name: Optional[str] = None
    phone: Optional[str] = None
    role: str = "driver"

class VehicleOut(BaseModel):
    id: int
    plate_no: str
    brand: Optional[str] = None
    model: Optional[str] = None
    color: Optional[str] = None
    vin: Optional[str] = None
    engine_no: Optional[str] = None
    displacement: Optional[str] = None
    fuel_type: str
    fuel_consumption_std: Decimal
    purchase_date: Optional[datetime] = None
    initial_mileage: int
    current_mileage: int
    annual_inspection_date: Optional[datetime] = None
    insurance_date: Optional[datetime] = None
    status: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class VehicleCreate(BaseModel):
    plate_no: str
    brand: Optional[str] = None
    model: Optional[str] = None
    color: Optional[str] = None
    vin: Optional[str] = None
    engine_no: Optional[str] = None
    displacement: Optional[str] = None
    fuel_type: str = "汽油"
    fuel_consumption_std: Decimal = Decimal("0")
    purchase_date: Optional[datetime] = None
    initial_mileage: int = 0
    current_mileage: int = 0
    annual_inspection_date: Optional[datetime] = None
    insurance_date: Optional[datetime] = None

class DriverOut(BaseModel):
    id: int
    name: str
    phone: Optional[str] = None
    license_no: Optional[str] = None
    license_type: Optional[str] = None
    issue_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None
    entry_date: Optional[datetime] = None
    safety_score: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class DriverCreate(BaseModel):
    name: str
    phone: Optional[str] = None
    license_no: Optional[str] = None
    license_type: Optional[str] = None
    issue_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None
    entry_date: Optional[datetime] = None

class DispatchOrderOut(BaseModel):
    id: int
    order_no: str
    vehicle_id: Optional[int] = None
    driver_id: Optional[int] = None
    applicant_name: Optional[str] = None
    applicant_dept: Optional[str] = None
    destination: str
    purpose: Optional[str] = None
    planned_start: Optional[datetime] = None
    planned_end: Optional[datetime] = None
    actual_start: Optional[datetime] = None
    actual_end: Optional[datetime] = None
    start_mileage: Optional[int] = None
    end_mileage: Optional[int] = None
    fuel_amount: Decimal
    fuel_cost: Decimal
    toll_cost: Decimal
    parking_cost: Decimal
    status: str
    remark: Optional[str] = None
    created_at: datetime
    vehicle: Optional[VehicleOut] = None
    driver: Optional[DriverOut] = None

    class Config:
        from_attributes = True

class DispatchOrderCreate(BaseModel):
    destination: str
    purpose: Optional[str] = None
    applicant_name: Optional[str] = None
    applicant_dept: Optional[str] = None
    planned_start: Optional[datetime] = None
    planned_end: Optional[datetime] = None

class DispatchAssign(BaseModel):
    vehicle_id: int
    driver_id: int

class DispatchStart(BaseModel):
    start_mileage: int

    @field_validator("start_mileage")
    @classmethod
    def validate_start_mileage(cls, v):
        if v < MILEAGE_MIN:
            raise ValueError(f"起始里程不能小于{MILEAGE_MIN}")
        if v > MILEAGE_MAX:
            raise ValueError(f"起始里程不能大于{MILEAGE_MAX}")
        return v

class DispatchComplete(BaseModel):
    end_mileage: int
    fuel_amount: Decimal = Decimal("0")
    fuel_cost: Decimal = Decimal("0")
    toll_cost: Decimal = Decimal("0")
    parking_cost: Decimal = Decimal("0")

    @field_validator("end_mileage")
    @classmethod
    def validate_end_mileage(cls, v):
        if v < MILEAGE_MIN:
            raise ValueError(f"结束里程不能小于{MILEAGE_MIN}")
        if v > MILEAGE_MAX:
            raise ValueError(f"结束里程不能大于{MILEAGE_MAX}")
        return v

    @field_validator("fuel_amount")
    @classmethod
    def validate_fuel_amount(cls, v):
        v = v.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if v < MONEY_MIN:
            raise ValueError("加油量不能为负数")
        if v > FUEL_AMOUNT_MAX:
            raise ValueError(f"加油量不能超过{FUEL_AMOUNT_MAX}升")
        return v

    @field_validator("fuel_cost", "toll_cost", "parking_cost")
    @classmethod
    def validate_cost_fields(cls, v):
        v = v.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if v < MONEY_MIN:
            raise ValueError("费用金额不能为负数")
        if v > MONEY_MAX:
            raise ValueError(f"费用金额不能超过{MONEY_MAX}")
        return v

class MaintenanceRecordOut(BaseModel):
    id: int
    vehicle_id: int
    maintenance_type: str
    scheduled_date: Optional[datetime] = None
    actual_date: Optional[datetime] = None
    mileage: Optional[int] = None
    cost: Decimal
    discount: Decimal
    paid_amount: Decimal
    content: Optional[str] = None
    provider: Optional[str] = None
    status: str
    created_at: datetime
    vehicle: Optional[VehicleOut] = None

    class Config:
        from_attributes = True

class MaintenanceRecordCreate(BaseModel):
    vehicle_id: int
    maintenance_type: str
    scheduled_date: Optional[datetime] = None
    actual_date: Optional[datetime] = None
    mileage: Optional[int] = None
    cost: Decimal = Decimal("0")
    discount: Decimal = Decimal("0")
    content: Optional[str] = None
    provider: Optional[str] = None

    @field_validator("cost")
    @classmethod
    def validate_cost(cls, v):
        v = v.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if v < MONEY_MIN:
            raise ValueError("维保费用不能为负数")
        if v > MONEY_MAX:
            raise ValueError(f"维保费用不能超过{MONEY_MAX}")
        return v

    @field_validator("discount")
    @classmethod
    def validate_discount(cls, v, values):
        v = v.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if v < MONEY_MIN:
            raise ValueError("折扣金额不能为负数")
        if v > MONEY_MAX:
            raise ValueError(f"折扣金额不能超过{MONEY_MAX}")
        cost = values.data.get("cost", Decimal("0"))
        if cost and v > cost:
            raise ValueError(f"折扣金额({v})不能超过原价({cost})")
        return v

    @field_validator("mileage")
    @classmethod
    def validate_mileage(cls, v):
        if v is not None:
            if v < MILEAGE_MIN:
                raise ValueError(f"里程不能小于{MILEAGE_MIN}")
            if v > MILEAGE_MAX:
                raise ValueError(f"里程不能大于{MILEAGE_MAX}")
        return v

class ExpenseOut(BaseModel):
    id: int
    vehicle_id: int
    expense_type: str
    amount: Decimal
    discount: Decimal
    paid_amount: Decimal
    date: Optional[datetime] = None
    mileage: Optional[int] = None
    remark: Optional[str] = None
    created_at: datetime
    vehicle: Optional[VehicleOut] = None

    class Config:
        from_attributes = True

class ExpenseCreate(BaseModel):
    vehicle_id: int
    expense_type: str
    amount: Decimal
    discount: Decimal = Decimal("0")
    date: Optional[datetime] = None
    mileage: Optional[int] = None
    remark: Optional[str] = None

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, v):
        v = v.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if v <= MONEY_MIN:
            raise ValueError("费用金额必须大于0")
        if v > MONEY_MAX:
            raise ValueError(f"费用金额不能超过{MONEY_MAX}")
        return v

    @field_validator("discount")
    @classmethod
    def validate_discount(cls, v, values):
        v = v.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if v < MONEY_MIN:
            raise ValueError("折扣金额不能为负数")
        if v > MONEY_MAX:
            raise ValueError(f"折扣金额不能超过{MONEY_MAX}")
        amount = values.data.get("amount", Decimal("0"))
        if amount and v > amount:
            raise ValueError(f"折扣金额({v})不能超过原价({amount})")
        return v

    @field_validator("mileage")
    @classmethod
    def validate_mileage(cls, v):
        if v is not None:
            if v < MILEAGE_MIN:
                raise ValueError(f"里程不能小于{MILEAGE_MIN}")
            if v > MILEAGE_MAX:
                raise ValueError(f"里程不能大于{MILEAGE_MAX}")
        return v

class DashboardStats(BaseModel):
    total_vehicles: int
    available_vehicles: int
    on_duty_vehicles: int
    in_repair_vehicles: int
    total_drivers: int
    pending_dispatches: int
    completed_dispatches_today: int
    total_expenses_this_month: Decimal

class MileageTrend(BaseModel):
    date: str
    mileage: int

class ExpenseTrend(BaseModel):
    month: str
    amount: Decimal

class UpcomingMaintenance(BaseModel):
    vehicle: VehicleOut
    maintenance_type: str
    scheduled_date: Optional[datetime] = None
    days_until: int

class DashboardOut(BaseModel):
    stats: DashboardStats
    mileage_trend: List[MileageTrend]
    expense_trend: List[ExpenseTrend]
    upcoming_maintenance: List[UpcomingMaintenance]
    recent_dispatches: List[DispatchOrderOut]

class DriverWorkloadStats(BaseModel):
    driver_id: int
    driver_name: str
    driver_phone: Optional[str] = None
    completed_orders: int
    total_mileage: int
    total_fuel_amount: Decimal
    total_fuel_cost: Decimal
    avg_fuel_consumption: Decimal
    safety_score: int
    month: str

    class Config:
        from_attributes = True

class DriverWorkloadQuery(BaseModel):
    year: Optional[int] = None
    month: Optional[int] = None
    driver_id: Optional[int] = None
