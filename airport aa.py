# -*- coding: utf-8 -*-
"""main.py - نقطه‌ی شروع برنامه؛ اتصال Model، View و Controller"""
from views.main_view import MainView
from controllers.flight_controller import FlightController
from models.flight_model import FlightModel   


def main():
    model = FlightModel()
    view = MainView()
    controller = FlightController(view, model)
    view.set_controller(controller)
    view.start()


if __name__ == "__main__":
    main()