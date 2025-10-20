from __future__ import annotations
import flet as ft
from typing import List, Tuple

from app.services.open_meteo import WeatherService
from app.ui.theme import app_theme
from app.ui.components import header_bar, search_row, current_weather_card
from app.ultils.weather_maps import code_to_desc


def build_hourly(data: dict) -> List[Tuple[str, float, int]]:
    """
    Devuelve lista de (hora_local, temp_c, weather_code) para 24 horas.
    """
    hourly = data.get("hourly") or {}
    times: List[str] = hourly.get("time") or []
    temps = hourly.get("temperature_2m") or []
    codes = hourly.get("weather_code") or []

    out: List[Tuple[str, float, int]] = []
    for i in range(min(len(times), len(temps), len(codes))):
        iso = times[i]  # "2025-10-15T09:00"
        hora = iso.split("T")[1][:5] if "T" in iso else iso
        out.append((hora, float(temps[i]), int(codes[i])))
    return out


def main(page: ft.Page):
    page.title = "Clima • Flet + Open-Meteo"
    page.theme = app_theme()
    page.padding = 16
    page.window.min_width = 360
    page.window.width = 420  # aspecto móvil en desktop
    page.scroll = ft.ScrollMode.ADAPTIVE

    ws = WeatherService()

    search, city_field = search_row(on_search=lambda city: None)
    current_card_ref = ft.Ref[ft.Card]()
    hourly_list_ref = ft.Ref[ft.ListView]()
    status_text = ft.Text("", size=12, color=ft.Colors.GREY)

    # Lista horizontal para horas
    hourly_lv = ft.ListView(
        horizontal=True,
        expand=False,
        height=120,
        spacing=8,
        padding=8,
        auto_scroll=False,
        ref=hourly_list_ref,
    )

    def render_current(city: str, data: dict):
        cur = data.get("current") or {}
        temp = cur.get("temperature_2m")
        hum = cur.get("relative_humidity_2m")
        wind = cur.get("wind_speed_10m")
        code = cur.get("weather_code")
        desc = code_to_desc(code)
        card = current_weather_card(city, temp, desc, hum, wind)
        current_card_ref.current = card
        return card

    def render_hourly(data: dict):
        hourly = build_hourly(data)
        hourly_lv.controls.clear()
        for h, t, _c in hourly:
            chip = ft.Container(
                content=ft.Column(
                    [ft.Text(h, size=12), ft.Text(f"{t:.0f}°", size=18, weight=ft.FontWeight.W_600)],
                    spacing=4,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=10,
                width=80,
                border_radius=12,
                bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
            )
            hourly_lv.controls.append(chip)
        hourly_lv.update()

    def do_search(city: str):
        city = (city or "").strip()
        if not city:
            status_text.value = "Escribe una ciudad."
            page.update()
            return
        status_text.value = "Buscando..."
        page.update()
        try:
            geo = ws.geocode_city(city)
            if not geo:
                status_text.value = "No encontré esa ciudad."
                page.update()
                return
            lat, lon = float(geo["latitude"]), float(geo["longitude"])
            label = f"{geo['name']}, {geo.get('country', '')}".strip().rstrip(",")
            data = ws.current_and_hourly(lat, lon)
            # Render
            content_col.controls = [
                render_current(label, data),
                ft.Text("Próximas 24h", size=14, weight=ft.FontWeight.W_600),
                hourly_lv,
                ft.Container(height=4),
                ft.Text("Fuente: Open-Meteo", size=12, color=ft.Colors.GREY),
            ]
            render_hourly(data)
            status_text.value = ""
            page.update()
        except Exception as e:
            status_text.value = f"Error: {e}"
            page.update()

    # Sustituye el callback placeholder
    search.controls[0].on_submit = lambda e: do_search(e.control.value)
    search.controls[1].on_click = lambda e: do_search(search.controls[0].value)

    # Layout principal tipo “mobile card stack”
    content_col = ft.Column(spacing=12, expand=True)

    page.appbar = header_bar("Clima (Flet)")
    page.add(
        ft.Column(
            [
                search,
                ft.Divider(),
                content_col,
                status_text,
            ],
            spacing=12,
            expand=True,
        )
    )

    # Búsqueda inicial
    city_field.value = "Madrid"
    page.update()
    do_search("Madrid")


ft.app(target=main)
