import tkinter as tk
from tkinter import ttk, messagebox

# ----------------------------- تم و رنگ‌ها -----------------------------
BG = "#EEF2F7"
CARD = "#FFFFFF"
PRIMARY = "#1E3A8A"
PRIMARY_LIGHT = "#3B5BDB"
ACCENT = "#F59E0B"
DANGER = "#DC2626"
SUCCESS = "#16A34A"
TEXT = "#1F2937"
MUTED = "#6B7280"
BORDER = "#D1D5DB"

FONT = "Vazirmatn"          # اگر نصب نبود، Tahoma استفاده می‌شود
FALLBACK_FONT = "Tahoma"

CITIES = ["تهران", "مشهد", "شیراز", "اصفهان", "تبریز", "اهواز",
          "کیش", "قشم", "رشت", "یزد", "کرمان", "بندرعباس"]
MONTHS = [f"{m:02d}" for m in range(1, 13)]
DAYS = [f"{d:02d}" for d in range(1, 32)]
YEARS = [str(y) for y in range(1405, 1408)]


class MainView(tk.Tk):
    def __init__(self):
        super().__init__()
        self.controller = None
        self.title("سامانه رزرو بلیط هواپیما")
        self.geometry("1100x720")
        self.minsize(1000, 650)
        self.configure(bg=BG)

        self.font_name = self._pick_font()
        self._setup_style()

        # متغیرهای فرم
        self.var_first = tk.StringVar()
        self.var_last = tk.StringVar()
        self.var_nid = tk.StringVar()
        self.var_phone = tk.StringVar()
        self.var_origin = tk.StringVar()
        self.var_dest = tk.StringVar()
        self.var_year = tk.StringVar(value=YEARS[0])
        self.var_month = tk.StringVar(value=MONTHS[0])
        self.var_day = tk.StringVar(value=DAYS[0])
        self.var_seats = tk.IntVar(value=1)
        self.var_hist_nid = tk.StringVar()

        self._build_header()
        self._build_body()
        self.show_page("booking")

    # ------------------------------------------------------------------
    # اتصال به Controller
    # ------------------------------------------------------------------
    def set_controller(self, controller):
        self.controller = controller

    def start(self):
        self.mainloop()

    # ------------------------------------------------------------------
    # استایل
    # ------------------------------------------------------------------
    def _pick_font(self):
        from tkinter import font as tkfont
        families = set(tkfont.families())
        return FONT if FONT in families else FALLBACK_FONT

    def f(self, size=10, weight="normal"):
        return (self.font_name, size, weight)

    def _setup_style(self):
        s = ttk.Style(self)
        s.theme_use("clam")

        s.configure("TCombobox", padding=6, fieldbackground="white",
                    font=self.f(10))
        self.option_add("*TCombobox*Listbox.font", self.f(10))
        s.configure("TSpinbox", padding=6, font=self.f(10))

        s.configure("Treeview", background="white", fieldbackground="white",
                    foreground=TEXT, rowheight=36, font=self.f(10),
                    borderwidth=0)
        s.configure("Treeview.Heading", background=PRIMARY, foreground="white",
                    font=self.f(10, "bold"), padding=8, relief="flat")
        s.map("Treeview.Heading", background=[("active", PRIMARY_LIGHT)])
        s.map("Treeview", background=[("selected", "#DBEAFE")],
              foreground=[("selected", PRIMARY)])

    def _button(self, parent, text, command, color=PRIMARY, fg="white"):
        b = tk.Button(parent, text=text, command=command, bg=color, fg=fg,
                      activebackground=color, activeforeground=fg,
                      font=self.f(10, "bold"), relief="flat", bd=0,
                      padx=18, pady=9, cursor="hand2")
        hover = {PRIMARY: PRIMARY_LIGHT, ACCENT: "#D97706",
                 DANGER: "#B91C1C", SUCCESS: "#15803D"}.get(color, color)
        b.bind("<Enter>", lambda e: b.config(bg=hover))
        b.bind("<Leave>", lambda e: b.config(bg=color))
        return b

    def _card(self, parent, title):
        outer = tk.Frame(parent, bg=CARD, highlightbackground=BORDER,
                         highlightthickness=1)
        tk.Label(outer, text=title, bg=CARD, fg=PRIMARY,
                 font=self.f(12, "bold"), anchor="e").pack(
            fill="x", padx=18, pady=(14, 4))
        tk.Frame(outer, bg=ACCENT, height=2).pack(fill="x", padx=18)
        body = tk.Frame(outer, bg=CARD)
        body.pack(fill="x", padx=18, pady=12)
        return outer, body

    # ------------------------------------------------------------------
    # هدر و ساختار کلی
    # ------------------------------------------------------------------
    def _build_header(self):
        header = tk.Frame(self, bg=PRIMARY, height=70)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="✈  سامانه رزرو بلیط هواپیما", bg=PRIMARY,
                 fg="white", font=self.f(18, "bold")).pack(side="right", padx=25)
        tk.Label(header, text="سفری راحت، رزروی سریع", bg=PRIMARY,
                 fg="#BFD0FF", font=self.f(10)).pack(side="left", padx=25)

    def _build_body(self):
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True)

        # منوی کناری (سمت راست)
        side = tk.Frame(body, bg=CARD, width=200,
                        highlightbackground=BORDER, highlightthickness=1)
        side.pack(side="right", fill="y")
        side.pack_propagate(False)

        self.nav_buttons = {}
        for key, text in (("booking", "🔍  جستجو و رزرو پرواز"),
                          ("history", "🕘  تاریخچه خرید")):
            b = tk.Button(side, text=text, anchor="e", relief="flat", bd=0,
                          font=self.f(11, "bold"), bg=CARD, fg=TEXT,
                          activebackground="#E0E7FF", cursor="hand2",
                          padx=20, pady=14,
                          command=lambda k=key: self.show_page(k))
            b.pack(fill="x", pady=(10 if key == "booking" else 0, 0))
            self.nav_buttons[key] = b

        # محتوای صفحات
        self.container = tk.Frame(body, bg=BG)
        self.container.pack(side="left", fill="both", expand=True,
                            padx=20, pady=15)

        self.pages = {
            "booking": self._build_booking_page(self.container),
            "history": self._build_history_page(self.container),
        }

    def show_page(self, key):
        for p in self.pages.values():
            p.pack_forget()
        self.pages[key].pack(fill="both", expand=True)
        for k, b in self.nav_buttons.items():
            b.config(bg="#E0E7FF" if k == key else CARD,
                     fg=PRIMARY if k == key else TEXT)
        if key == "history" and not self.var_hist_nid.get():
            self.var_hist_nid.set(self.var_nid.get())

    # ------------------------------------------------------------------
    # فیلد کمکی (برچسب راست، ورودی چپ‌تر)
    # ------------------------------------------------------------------
    def _field(self, parent, row, pair, label, widget):
        """pair=0 ستون راست، pair=1 ستون چپ"""
        lbl_col = 3 - 2 * pair
        tk.Label(parent, text=label, bg=CARD, fg=MUTED, font=self.f(10),
                 anchor="e").grid(row=row, column=lbl_col, sticky="e",
                                  padx=(10, 6), pady=7)
        widget.grid(row=row, column=lbl_col - 1, sticky="ew", padx=(0, 18),
                    pady=7)

    def _entry(self, parent, var, only_digits=False, max_len=None):
        e = tk.Entry(parent, textvariable=var, justify="right",
                     font=self.f(10), relief="flat", bd=0,
                     highlightthickness=1, highlightbackground=BORDER,
                     highlightcolor=PRIMARY_LIGHT, bg="white")
        if only_digits:
            def validate(new):
                return (new == "" or new.isdigit()) and \
                       (max_len is None or len(new) <= max_len)
            e.config(validate="key",
                     validatecommand=(self.register(validate), "%P"))
        e.configure(width=24)
        return e

    # ------------------------------------------------------------------
    # صفحه جستجو و رزرو
    # ------------------------------------------------------------------
    def _build_booking_page(self, parent):
        page = tk.Frame(parent, bg=BG)

        # --- کارت مشخصات مسافر
        c1, b1 = self._card(page, "👤  مشخصات مسافر")
        c1.pack(fill="x")
        for i in (0, 2):
            b1.columnconfigure(i, weight=1)
        self._field(b1, 0, 0, "نام", self._entry(b1, self.var_first))
        self._field(b1, 0, 1, "نام خانوادگی", self._entry(b1, self.var_last))
        self._field(b1, 1, 0, "کد ملی",
                    self._entry(b1, self.var_nid, True, 10))
        self._field(b1, 1, 1, "شماره تلفن",
                    self._entry(b1, self.var_phone, True, 11))

        # --- کارت اطلاعات پرواز
        c2, b2 = self._card(page, "🛫  اطلاعات پرواز")
        c2.pack(fill="x", pady=(12, 0))
        for i in (0, 2):
            b2.columnconfigure(i, weight=1)

        origin = ttk.Combobox(b2, textvariable=self.var_origin, values=CITIES,
                              state="readonly", justify="right", width=22)
        dest = ttk.Combobox(b2, textvariable=self.var_dest, values=CITIES,
                            state="readonly", justify="right", width=22)
        self._field(b2, 0, 0, "مبدا", origin)
        self._field(b2, 0, 1, "مقصد", dest)

        # تاریخ (سال / ماه / روز)
        date_frame = tk.Frame(b2, bg=CARD)
        ttk.Combobox(date_frame, textvariable=self.var_day, values=DAYS,
                     state="readonly", width=4, justify="center").pack(side="left")
        tk.Label(date_frame, text="/", bg=CARD).pack(side="left")
        ttk.Combobox(date_frame, textvariable=self.var_month, values=MONTHS,
                     state="readonly", width=4, justify="center").pack(side="left")
        tk.Label(date_frame, text="/", bg=CARD).pack(side="left")
        ttk.Combobox(date_frame, textvariable=self.var_year, values=YEARS,
                     state="readonly", width=6, justify="center").pack(side="left")
        self._field(b2, 1, 0, "تاریخ پرواز (شمسی)", date_frame)

        spin = ttk.Spinbox(b2, from_=1, to=9, textvariable=self.var_seats,
                           width=6, justify="center", state="readonly")
        self._field(b2, 1, 1, "تعداد مسافر", spin)

        btn_row = tk.Frame(b2, bg=CARD)
        btn_row.grid(row=2, column=0, columnspan=4, sticky="e", pady=(8, 0))
        self._button(btn_row, "🔍  جستجوی پروازها", self._on_search_click,
                     ACCENT, "#1F2937").pack(side="right")

        # --- نتایج
        c3 = tk.Frame(page, bg=CARD, highlightbackground=BORDER,
                      highlightthickness=1)
        c3.pack(fill="both", expand=True, pady=(12, 0))
        tk.Label(c3, text="✈  پروازهای موجود", bg=CARD, fg=PRIMARY,
                 font=self.f(12, "bold"), anchor="e").pack(
            fill="x", padx=18, pady=(12, 6))

        cols = ("capacity", "price", "time", "flight_no", "airline")  # راست به چپ
        self.flights_tree = ttk.Treeview(c3, columns=cols, show="headings",
                                         height=6, selectmode="browse")
        heads = {"airline": "نام ایرلاین", "flight_no": "شماره پرواز",
                 "time": "ساعت حرکت", "price": "قیمت بلیط (تومان)",
                 "capacity": "ظرفیت باقی‌مانده"}
        for c in cols:
            self.flights_tree.heading(c, text=heads[c], anchor="center")
            self.flights_tree.column(c, anchor="center", width=140)
        self.flights_tree.pack(fill="both", expand=True, padx=18)
        self.flights_tree.tag_configure("odd", background="#F8FAFC")
        self.flights_tree.tag_configure("full", foreground=DANGER)

        bar = tk.Frame(c3, bg=CARD)
        bar.pack(fill="x", padx=18, pady=12)
        self._button(bar, "✅  انتخاب پرواز و رزرو بلیط", self._on_reserve_click,
                     SUCCESS).pack(side="right")
        self.lbl_hint = tk.Label(bar, text="", bg=CARD, fg=MUTED,
                                 font=self.f(9))
        self.lbl_hint.pack(side="left")
        return page

    # ------------------------------------------------------------------
    # صفحه تاریخچه
    # ------------------------------------------------------------------
    def _build_history_page(self, parent):
        page = tk.Frame(parent, bg=BG)

        c1, b1 = self._card(page, "🔎  مشاهده تاریخچه خرید")
        c1.pack(fill="x")
        row = tk.Frame(b1, bg=CARD)
        row.pack(fill="x")
        tk.Label(row, text="کد ملی", bg=CARD, fg=MUTED,
                 font=self.f(10)).pack(side="right", padx=(0, 8))
        self._entry(row, self.var_hist_nid, True, 10).pack(side="right",
                                                           padx=6)
        self._button(row, "نمایش تاریخچه", self._on_history_click).pack(
            side="right", padx=10)

        c2 = tk.Frame(page, bg=CARD, highlightbackground=BORDER,
                      highlightthickness=1)
        c2.pack(fill="both", expand=True, pady=(12, 0))
        cols = ("status", "total", "seats", "time", "date", "route",
                "airline", "id")
        self.history_tree = ttk.Treeview(c2, columns=cols, show="headings",
                                         selectmode="browse")
        heads = {"id": "کد رزرو", "airline": "ایرلاین", "route": "مسیر",
                 "date": "تاریخ", "time": "ساعت", "seats": "مسافر",
                 "total": "مبلغ کل (تومان)", "status": "وضعیت"}
        widths = {"id": 70, "airline": 110, "route": 160, "date": 100,
                  "time": 70, "seats": 70, "total": 130, "status": 90}
        for c in cols:
            self.history_tree.heading(c, text=heads[c], anchor="center")
            self.history_tree.column(c, anchor="center", width=widths[c])
        self.history_tree.pack(fill="both", expand=True, padx=18,
                               pady=(18, 6))
        self.history_tree.tag_configure("cancelled", foreground=MUTED)
        self.history_tree.tag_configure("active", foreground=SUCCESS)

        bar = tk.Frame(c2, bg=CARD)
        bar.pack(fill="x", padx=18, pady=12)
        self._button(bar, "❌  لغو رزرو انتخاب‌شده", self._on_cancel_click,
                     DANGER).pack(side="right")
        return page

    # ------------------------------------------------------------------
    # رویدادها (فقط داده را جمع می‌کنند و به Controller می‌دهند)
    # ------------------------------------------------------------------
    def get_passenger_data(self):
        return {
            "first_name": self.var_first.get().strip(),
            "last_name": self.var_last.get().strip(),
            "national_id": self.var_nid.get().strip(),
            "phone": self.var_phone.get().strip(),
        }

    def get_search_data(self):
        return {
            "origin": self.var_origin.get(),
            "destination": self.var_dest.get(),
            "date": f"{self.var_year.get()}/{self.var_month.get()}/"
                    f"{self.var_day.get()}",
            "seats": int(self.var_seats.get()),
        }

    def _on_search_click(self):
        data = self.get_search_data()
        if not data["origin"] or not data["destination"]:
            self.show_message("warning", "لطفاً مبدا و مقصد را انتخاب کنید.")
            return
        if data["origin"] == data["destination"]:
            self.show_message("warning", "مبدا و مقصد نمی‌توانند یکسان باشند.")
            return
        if self.controller:
            self.controller.on_search(data)

    def _on_reserve_click(self):
        sel = self.flights_tree.selection()
        if not sel:
            self.show_message("warning", "ابتدا یک پرواز را از لیست انتخاب کنید.")
            return
        p = self.get_passenger_data()
        if not all(p.values()):
            self.show_message("warning", "لطفاً مشخصات مسافر را کامل وارد کنید.")
            return
        flight_id = int(sel[0])
        seats = int(self.var_seats.get())
        if messagebox.askyesno("تأیید رزرو",
                               f"رزرو {seats} بلیط برای پرواز انتخاب‌شده انجام شود؟"):
            if self.controller:
                self.controller.on_reserve(flight_id, p, seats)

    def _on_history_click(self):
        nid = self.var_hist_nid.get().strip()
        if len(nid) != 10:
            self.show_message("warning", "کد ملی باید ۱۰ رقم باشد.")
            return
        if self.controller:
            self.controller.on_load_history(nid)

    def _on_cancel_click(self):
        sel = self.history_tree.selection()
        if not sel:
            self.show_message("warning", "یک رزرو را برای لغو انتخاب کنید.")
            return
        status = self.history_tree.set(sel[0], "status")
        if status != "فعال":
            self.show_message("info", "این رزرو قبلاً لغو شده است.")
            return
        if messagebox.askyesno("لغو رزرو", "آیا از لغو این رزرو مطمئن هستید؟"):
            if self.controller:
                self.controller.on_cancel(int(sel[0]))

    # ------------------------------------------------------------------
    # متدهایی که Controller صدا می‌زند
    # ------------------------------------------------------------------
    def show_flights(self, flights):
        self.flights_tree.delete(*self.flights_tree.get_children())
        for i, fl in enumerate(flights):
            tags = ["odd"] if i % 2 else []
            if fl["remaining_seats"] <= 0:
                tags.append("full")
            self.flights_tree.insert(
                "", "end", iid=str(fl["id"]), tags=tags,
                values=(fl["remaining_seats"], f"{fl['price']:,}",
                        fl["departure_time"], fl["flight_number"],
                        fl["airline"]))
        self.lbl_hint.config(
            text=f"{len(flights)} پرواز یافت شد" if flights
            else "پروازی برای این مسیر و تاریخ یافت نشد")

    def show_history(self, rows):
        self.history_tree.delete(*self.history_tree.get_children())
        for r in rows:
            active = r["status"] == "فعال"
            self.history_tree.insert(
                "", "end", iid=str(r["id"]),
                tags=("active" if active else "cancelled",),
                values=(r["status"], f"{r['total_price']:,}", r["seats"],
                        r["time"], r["date"],
                        f"{r['origin']} ← {r['destination']}",
                        r["airline"], r["id"]))

    def show_message(self, kind, text):
        if kind == "error":
            messagebox.showerror("خطا", text)
        elif kind == "warning":
            messagebox.showwarning("توجه", text)
        else:
            messagebox.showinfo("پیام", text)


# ----------------------------------------------------------------------
# تست مستقل View با داده‌ی نمایشی (بدون Controller و MySQL)
# ----------------------------------------------------------------------
if __name__ == "__main__":
    class DemoController:
        def __init__(self, view):
            self.view = view

        def on_search(self, data):
            self.view.show_flights([
                {"id": 1, "airline": "ایران‌ایر", "flight_number": "IR-701",
                 "departure_time": "08:30", "price": 2450000,
                 "remaining_seats": 24},
                {"id": 2, "airline": "ماهان", "flight_number": "W5-1142",
                 "departure_time": "13:15", "price": 2890000,
                 "remaining_seats": 5},
                {"id": 3, "airline": "آسمان", "flight_number": "EP-330",
                 "departure_time": "18:45", "price": 2300000,
                 "remaining_seats": 0},
            ])

        def on_reserve(self, flight_id, passenger, seats):
            self.view.show_message("info", "رزرو با موفقیت انجام شد.")

        def on_load_history(self, nid):
            self.view.show_history([
                {"id": 11, "airline": "ماهان", "flight_number": "W5-1142",
                 "origin": "تهران", "destination": "مشهد",
                 "date": "1405/08/25", "time": "13:15", "seats": 2,
                 "total_price": 5780000, "status": "فعال"},
                {"id": 9, "airline": "آسمان", "flight_number": "EP-330",
                 "origin": "شیراز", "destination": "تهران",
                 "date": "1405/07/02", "time": "18:45", "seats": 1,
                 "total_price": 2300000, "status": "لغو شده"},
            ])

        def on_cancel(self, reservation_id):
            self.view.show_message("info", "رزرو لغو شد.")

    app = MainView()
    app.set_controller(DemoController(app))
    app.start()