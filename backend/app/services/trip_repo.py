from datetime import datetime
from typing import List, Optional
from ..database import get_db_connection
from ..models.schemas import TripPlan, TripRecordSummary


def save_trip(plan: TripPlan) -> int:
    """保存新行程并返回自增 ID"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    title = f"{plan.city} {len(plan.days)}日游"

    conn = get_db_connection()
    try:
        cursor = conn.execute(
            """
            INSERT INTO trip_plans (title, city, start_date, end_date, travel_days, plan_json, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (title, plan.city, plan.start_date, plan.end_date, len(plan.days), plan.model_dump_json(), now, now),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def update_trip(trip_id: int, plan: TripPlan) -> bool:
    """[创新2+4联动] 对话微调后，同步更新数据库里的行程"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    plan.id = trip_id
    conn = get_db_connection()
    try:
        cursor = conn.execute(
            "UPDATE trip_plans SET plan_json = ?, updated_at = ? WHERE id = ?",
            (plan.model_dump_json(), now, trip_id),
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


def list_trips() -> List[TripRecordSummary]:
    """按创建时间倒序查询所有历史行程摘要"""
    conn = get_db_connection()
    try:
        rows = conn.execute(
            "SELECT id, title, city, start_date, end_date, travel_days, created_at FROM trip_plans ORDER BY id DESC"
        ).fetchall()
        return [TripRecordSummary(**dict(row)) for row in rows]
    finally:
        conn.close()


def get_trip_by_id(trip_id: int) -> Optional[TripPlan]:
    """按 ID 获取完整行程"""
    conn = get_db_connection()
    try:
        row = conn.execute("SELECT id, plan_json FROM trip_plans WHERE id = ?", (trip_id,)).fetchone()
        if not row:
            return None
        plan = TripPlan.model_validate_json(row["plan_json"])
        plan.id = row["id"]
        return plan
    finally:
        conn.close()


def delete_trip(trip_id: int) -> bool:
    """删除指定历史行程"""
    conn = get_db_connection()
    try:
        cursor = conn.execute("DELETE FROM trip_plans WHERE id = ?", (trip_id,))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()