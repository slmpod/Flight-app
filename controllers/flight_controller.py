from utils.errors import BookingError
from utils import validators as v


class FlightController:
    def __init__(self, view, model):
        self.view = view
        self.model = model
        self._last_search = None      # برای تازه‌سازی ظرفیت بعد از رزرو
        self._history_nid = None      # برای تازه‌سازی تاریخچه بعد از لغو

    # ------------------------------------------------------------------
    # جستجوی پرواز
    # ------------------------------------------------------------------
    def on_search(self, data):
        error = (v.validate_jalali_date(data["date"])
                 or v.validate_seats(data["seats"]))
        if error:
            self.view.show_message("warning", error)
            return

        self._last_search = data
        self._load_flights(data)

    def _load_flights(self, data):
        try:
            flights = self.model.search_flights(
                data["origin"], data["destination"],
                data["date"], data["seats"])
        except BookingError as e:
            self.view.show_message("warning", str(e))
            return
        except Exception as e:
            self.view.show_message("error", f"خطا در دریافت پروازها:\n{e}")
            return

        self.view.show_flights(flights)

    # ------------------------------------------------------------------
    # رزرو بلیط
    # ------------------------------------------------------------------
    def on_reserve(self, flight_id, passenger, seats):
        error = v.validate_passenger(passenger) or v.validate_seats(seats)
        if error:
            self.view.show_message("warning", error)
            return

        try:
            reservation_id = self.model.create_reservation(
                flight_id, passenger, seats)
        except BookingError as e:
            self.view.show_message("warning", str(e))
            return
        except Exception as e:
            self.view.show_message("error", f"خطا در ثبت رزرو:\n{e}")
            return

        self.view.show_message(
            "info", f"رزرو شما با موفقیت ثبت شد.\nکد رزرو: {reservation_id}")

        # ظرفیت باقی‌مانده تغییر کرده؛ لیست را دوباره بخوان
        if self._last_search:
            self._load_flights(self._last_search)

    # ------------------------------------------------------------------
    # تاریخچه و لغو
    # ------------------------------------------------------------------
    def on_load_history(self, national_id):
        error = v.validate_national_id(national_id)
        if error:
            self.view.show_message("warning", error)
            return

        self._history_nid = national_id
        self._load_history()

    def _load_history(self):
        try:
            rows = self.model.get_history(self._history_nid)
        except Exception as e:
            self.view.show_message("error", f"خطا در دریافت تاریخچه:\n{e}")
            return

        self.view.show_history(rows)
        if not rows:
            self.view.show_message("info", "برای این کد ملی خریدی ثبت نشده است.")

    def on_cancel(self, reservation_id):
        try:
            self.model.cancel_reservation(reservation_id)
        except BookingError as e:
            self.view.show_message("warning", str(e))
            return
        except Exception as e:
            self.view.show_message("error", f"خطا در لغو رزرو:\n{e}")
            return

        self.view.show_message("info", "رزرو با موفقیت لغو شد.")
        if self._history_nid:
            self._load_history()
        if self._last_search:
            self._load_flights(self._last_search)