import mysql.connector

from models.db_config import DB_CONFIG
from utils.errors import BookingError

STATUS_FA = {"active": "فعال", "cancelled": "لغو شده"}


def _fmt_time(value):
    total = int(value.total_seconds())
    return f"{total // 3600:02d}:{(total % 3600) // 60:02d}"


class FlightModel:
    def _connect(self):
        return mysql.connector.connect(**DB_CONFIG)

    # ------------------------------------------------------------------
    # جستجوی پرواز
    # ------------------------------------------------------------------
    def search_flights(self, origin, destination, date, seats):
        conn = self._connect()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                """SELECT id, airline, flight_number, departure_time,
                          price, remaining_seats
                   FROM flights
                   WHERE origin = %s AND destination = %s AND flight_date = %s
                   ORDER BY departure_time""",
                (origin, destination, date))
            rows = cur.fetchall()
        finally:
            conn.close()

        for r in rows:
            r["departure_time"] = _fmt_time(r["departure_time"])
        return rows

    # ------------------------------------------------------------------
    # رزرو بلیط (در یک تراکنش، با قفل روی ردیف پرواز)
    # ------------------------------------------------------------------
    def create_reservation(self, flight_id, passenger, seats):
        conn = self._connect()
        try:
            conn.start_transaction()
            cur = conn.cursor(dictionary=True)

            # قفل ردیف پرواز تا دو نفر همزمان ظرفیت را رد نکنند
            cur.execute(
                "SELECT price, remaining_seats FROM flights "
                "WHERE id = %s FOR UPDATE", (flight_id,))
            flight = cur.fetchone()
            if flight is None:
                raise BookingError("این پرواز پیدا نشد.")
            if flight["remaining_seats"] < seats:
                raise BookingError(
                    f"ظرفیت کافی نیست. ظرفیت باقی‌مانده: "
                    f"{flight['remaining_seats']}")

            # ثبت مسافر (اگر کد ملی قبلاً بوده، اطلاعاتش به‌روز می‌شود)
            cur.execute(
                """INSERT INTO passengers (first_name, last_name, national_id, phone)
                   VALUES (%s, %s, %s, %s)
                   ON DUPLICATE KEY UPDATE
                       first_name = VALUES(first_name),
                       last_name  = VALUES(last_name),
                       phone      = VALUES(phone),
                       id         = LAST_INSERT_ID(id)""",
                (passenger["first_name"], passenger["last_name"],
                 passenger["national_id"], passenger["phone"]))
            passenger_id = cur.lastrowid

            total = flight["price"] * seats
            cur.execute(
                """INSERT INTO reservations
                       (passenger_id, flight_id, seats, total_price)
                   VALUES (%s, %s, %s, %s)""",
                (passenger_id, flight_id, seats, total))
            reservation_id = cur.lastrowid

            cur.execute(
                "UPDATE flights SET remaining_seats = remaining_seats - %s "
                "WHERE id = %s", (seats, flight_id))

            conn.commit()
            return reservation_id
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # ------------------------------------------------------------------
    # لغو رزرو
    # ------------------------------------------------------------------
    def cancel_reservation(self, reservation_id):
        conn = self._connect()
        try:
            conn.start_transaction()
            cur = conn.cursor(dictionary=True)

            cur.execute(
                "SELECT flight_id, seats, status FROM reservations "
                "WHERE id = %s FOR UPDATE", (reservation_id,))
            res = cur.fetchone()
            if res is None:
                raise BookingError("این رزرو پیدا نشد.")
            if res["status"] == "cancelled":
                raise BookingError("این رزرو قبلاً لغو شده است.")

            cur.execute(
                "UPDATE reservations SET status = 'cancelled' WHERE id = %s",
                (reservation_id,))
            cur.execute(
                "UPDATE flights SET remaining_seats = remaining_seats + %s "
                "WHERE id = %s", (res["seats"], res["flight_id"]))

            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # ------------------------------------------------------------------
    # تاریخچه خرید
    # ------------------------------------------------------------------
    def get_history(self, national_id):
        conn = self._connect()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                """SELECT r.id, f.airline, f.flight_number, f.origin,
                          f.destination, f.flight_date AS date,
                          f.departure_time AS time, r.seats,
                          r.total_price, r.status
                   FROM reservations r
                   JOIN passengers p ON p.id = r.passenger_id
                   JOIN flights f    ON f.id = r.flight_id
                   WHERE p.national_id = %s
                   ORDER BY r.created_at DESC, r.id DESC""",
                (national_id,))
            rows = cur.fetchall()
        finally:
            conn.close()

        for r in rows:
            r["time"] = _fmt_time(r["time"])
            r["status"] = STATUS_FA[r["status"]]
        return rows