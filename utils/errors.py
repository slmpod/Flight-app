"""utils/errors.py - خطاهای مشترک بین Model و Controller"""


class BookingError(Exception):
    """خطای قابل نمایش به کاربر (مثلاً ظرفیت کافی نیست، رزرو پیدا نشد).

    Model هر وقت مشکلی در منطق رزرو بود این خطا را raise می‌کند
    و Controller متن آن را مستقیم به کاربر نشان می‌دهد.
    """