from __future__ import annotations
import flet as ft


def header_bar(title: str) -> ft.AppBar:
    return ft.AppBar(
        title=ft.Text(title, weight=ft.FontWeight.W_700),
        center_title=True)
   

def search_row(on_search):
    city_field = ft.TextField(
        hint_text="Ciudad (ej: Madrid, Buenos Aires, CDMX...)",
        expand=True,
        autofocus=True,
        # No usamos KeyboardType ni TextInputAction para máxima compatibilidad
        on_submit=lambda e: on_search(e.control.value),
    )
    btn = ft.FilledButton(
        "Buscar",
        icon=ft.Icons.SEARCH,
        on_click=lambda e: on_search(city_field.value),
    )
    return ft.Row([city_field, btn], spacing=8), city_field

def current_weather_card(city: str, temp: float | None, desc: str,
                         humidity: int | None, wind: float | None) -> ft.Card:
    body = ft.Column(
        [
            ft.Text(city, size=20, weight=ft.FontWeight.W_700),
            ft.Row(
                [
                    ft.Text(
                        f"{temp:.1f} °C" if temp is not None else "— °C",
                        size=42,
                        weight=ft.FontWeight.W_700,
                    ),
                    ft.VerticalDivider(),
                    ft.Column(
                        [
                            ft.Text(f"Estado: {desc}"),
                            ft.Text(f"Humedad: {humidity if humidity is not None else '—'} %"),
                            ft.Text(f"Viento: {wind:.1f} km/h" if wind is not None else "Viento: —"),
                        ],
                        spacing=2,
                        tight=True,
                    ),
                ],
                alignment=ft.MainAxisAlignment.START,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        ],
        spacing=12,
    )
    return ft.Card(content=ft.Container(content=body, padding=16))