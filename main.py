import flet as ft
import json, os, asyncio
from pathlib import Path
import sys

if getattr(sys, "frozen", False):
    APP_DIR = Path(sys.executable).parent
else:
    APP_DIR = Path(__file__).parent

ICON_PATH = APP_DIR / "icon.ico"
NOTES_PATH = APP_DIR / "notes.json"

if not NOTES_PATH.exists():
    NOTES_PATH.write_text("{}", encoding="utf-8")

try:
    notes = json.loads(NOTES_PATH.read_text(encoding="utf-8"))
except (json.JSONDecodeError, OSError):
    notes = {}

def main(page: ft.Page):
    global notes
    current_note = next(iter(notes), None)
    last_key=0
    visible_notes = list(notes.keys())

    save_task = None

    page.window.width=1200
    page.window.height=700
    page.title = "PyNotepad"
    page.window.icon = str(ICON_PATH.resolve())

    async def auto_save(note_id):
        await asyncio.sleep(1.5)

        if note_id is None or current_note != note_id:
            return

        save_note(note_id)
        await show_saved()

    def schedule_auto_save(e):
        nonlocal save_task

        if save_task and not save_task.done():
            save_task.cancel()

        note_id = current_note

        save_task = page.run_task(auto_save, note_id)

    def update_word_count():
        text = notepad.value or ""

        words_text.value = (
            f"Word count: {len(text.split())} "
            f"Character count: {len(text)} "
            f"Lines: {len(text.splitlines())}"
        )
        page.update()

    notepad = ft.TextField(
        bgcolor="#F8FAFC",
        border=ft.NoInputBorder(),
        expand=True,
        multiline=True,
        min_lines=30,
        max_lines=30,
        text_style=ft.TextStyle(
            color="#1E293B",
            size=15
        ),
        on_change=lambda e: (
            update_word_count(),
            schedule_auto_save(e)
        )
    )

    content = ft.Container(
        content=notepad,
        expand=True,
        padding=10,
        bgcolor="#F8FAFC",
    )

    def apply_text_style(family, size):
        notepad.text_style = ft.TextStyle(
            font_family=family,
            size=size,
            color="#1E293B"
        )

        page.update()

    def change_note(e):
        nonlocal current_note, save_task

        selected = e.control.selected_index

        if selected is None or selected >= len(visible_notes):
            return

        next_note = visible_notes[selected]

        if save_task and not save_task.done():
            save_task.cancel()

        if current_note is not None and current_note in notes:
            notes[current_note]["title"] = title_field.value or "Untitled"
            notes[current_note]["content"] = notepad.value or ""
            notes[current_note]["font"] = notepad.text_style.font_family
            notes[current_note]["font_size"] = notepad.text_style.size

            write_json()

        current_note = next_note

        data = notes[current_note]

        title_field.value = data.get("title", "Untitled")
        notepad.value = data.get("content", "")

        apply_text_style(
            data.get("font", "Arial"),
            int(data.get("font_size", 16))
        )

        choose_font.value = data.get("font", "Arial").lower()
        font_slider.value = data.get("font_size", 16)

        pin.icon = (
            ft.Icons.PUSH_PIN
            if data.get("is_pinned", False)
            else ft.Icons.PUSH_PIN_OUTLINED
        )

        update_word_count()
        page.update()

    nav_rail = ft.NavigationRail(
        bgcolor="#FFFFFF",
        selected_index=0,
        label_type=ft.NavigationRailLabelType.ALL,
        extended=True,
        min_width=90,
        min_extended_width=300,

        indicator_color="#E8F0FA",

        selected_label_text_style=ft.TextStyle(
            color="#2563EB",
            weight=ft.FontWeight.BOLD,
            size=13,
        ),

        unselected_label_text_style=ft.TextStyle(
            color="#64748B",
            size=13,
        ),

        destinations=[],
        on_change=change_note
    )

    def update_rail():
        visible_notes.clear()
        nav_rail.destinations.clear()

        query = (search_field.value or "").lower().strip()

        sorted_notes = sorted(
            notes.items(),
            key=lambda item: not item[1].get("is_pinned", False)
        )

        for key, data in sorted_notes:
            title = data.get("title", "Untitled")
            content = data.get("content", "")

            if query and query not in title.lower() and query not in content.lower():
                continue

            visible_notes.append(key)

            icon = (
                ft.Icons.PUSH_PIN
                if data.get("is_pinned", False)
                else ft.Icons.NOTE
            )

            nav_rail.destinations.append(
                ft.NavigationRailDestination(
                    icon=icon,
                    label=title
                )
            )

        if current_note in visible_notes:
            nav_rail.selected_index = visible_notes.index(current_note)
        else:
            nav_rail.selected_index = None

        page.update()

    def search_notes(e):
        update_rail()

    def change_font_size(e):
        apply_text_style(notepad.text_style.font_family,e.control.value)

    def change_font(e):
        apply_text_style(e.control.value,notepad.text_style.size)

    def write_json():
        temp_path = NOTES_PATH.with_suffix(".tmp")

        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(notes, f, ensure_ascii=False, indent=2)

        os.replace(temp_path, NOTES_PATH)

    def pin_note(e=None):
        if current_note is None or current_note not in notes:
            return

        data = notes[current_note]

        data["is_pinned"] = not data.get("is_pinned", False)

        pin.icon = (
            ft.Icons.PUSH_PIN
            if data["is_pinned"]
            else ft.Icons.PUSH_PIN_OUTLINED
        )

        write_json()
        update_rail()

    def load_note(index):
        nonlocal current_note

        title = visible_notes[index]
        current_note = title

        data = notes[title]

        title_field.value = data["title"]
        notepad.value = data["content"]

        apply_text_style(
            data.get("font", "Arial"),
            int(data.get("font_size", 16))
        )

        choose_font.value = data.get("font", "Arial").lower()
        font_slider.value = data.get("font_size", 16)

        pin.icon = (
            ft.Icons.PUSH_PIN
            if data.get("is_pinned", False)
            else ft.Icons.PUSH_PIN_OUTLINED
        )

        update_word_count()
        page.update()

    def save_note(index):
        if index is None or index not in notes:
            return
        notes[index]["title"] = title_field.value or "Untitled"
        notes[index]["content"] = notepad.value or ""
        notes[index]['font'] = notepad.text_style.font_family
        notes[index]['font_size'] = notepad.text_style.size

        write_json()
        update_rail()

    def save_txt():
        if current_note is None or current_note not in notes:
            return

        save_note(current_note)

        title = notes[current_note]["title"]

        invalid = '<>:"/\\|?*'

        filename = "".join(
            "_" if char in invalid else char
            for char in title
        ).strip().rstrip(" .")

        filename = filename or "Untitled"

        reserved = {
            "CON", "PRN", "AUX", "NUL",
            *(f"COM{i}" for i in range(1, 10)),
            *(f"LPT{i}" for i in range(1, 10))
        }

        if filename.upper() in reserved:
            filename = "_" + filename

        export_path = APP_DIR / f"{filename}.txt"

        export_path.write_text(
            notes[current_note]["content"],
            encoding="utf-8"
        )

        info_box = ft.AlertDialog(
            title=ft.Text("Notice"),
            content=ft.Text(f"Saved to:\n{export_path}")
        )

        page.show_dialog(info_box)

    def add_note():
        nonlocal last_key, current_note, save_task

        # Cancel pending autosave.
        if save_task and not save_task.done():
            save_task.cancel()

        # Save the current note before switching.
        if current_note is not None and current_note in notes:
            notes[current_note]["title"] = title_field.value or "Untitled"
            notes[current_note]["content"] = notepad.value or ""
            notes[current_note]["font"] = notepad.text_style.font_family
            notes[current_note]["font_size"] = notepad.text_style.size

        numeric_keys = [
            int(key)
            for key in notes
            if str(key).isdigit()
        ]

        last_key = max(numeric_keys, default=-1) + 1

        while str(last_key) in notes:
            last_key += 1

        new_key = str(last_key)

        notes[new_key] = {
            "title": "Untitled",
            "content": "",
            "font": "Arial",
            "font_size": 16,
            "is_pinned": False
        }

        current_note = new_key

        write_json()

        search_field.value = ""

        update_rail()

        nav_rail.selected_index = visible_notes.index(new_key)

        load_note(nav_rail.selected_index)

    def del_note(e):
        nonlocal current_note

        if current_note not in notes:
            return

        del notes[current_note]

        write_json()
        update_rail()

        if visible_notes:
            nav_rail.selected_index = 0
            load_note(0)
        else:
            current_note = None
            nav_rail.selected_index = None
            title_field.value = ""
            notepad.value = ""
            update_word_count()

        page.update()

    def on_keyboard(e: ft.KeyboardEvent):
        if e.ctrl and e.key.lower() == "s":
            if save_note(current_note):
                page.run_task(show_saved)

        elif e.ctrl and e.key.lower() == "n":
            add_note()

        elif e.ctrl and e.key.lower() == "f":
            page.run_task(search_field.focus)

        elif e.ctrl and e.key.lower() == "p":
            if current_note is not None:
                pin_note()

        elif e.key == "Delete" and e.control and e.shift:
            if current_note is not None:
                del_note(e)
    page.on_keyboard_event = on_keyboard

    async def show_saved():
        saved_text.visible = True
        page.update()

        await asyncio.sleep(2)

        saved_text.visible=False
        page.update()

    save_btn = ft.Button("Save",icon= ft.Icons.SAVE,style=ft.ButtonStyle(text_style=ft.TextStyle(size=20,font_family="Arial",weight=ft.FontWeight.BOLD)), on_click=lambda e: (save_note(current_note) and page.run_task(show_saved)))
    new_note = ft.Button("New note", icon=ft.Icons.NOTE_ADD, style=ft.ButtonStyle(
        text_style=ft.TextStyle(size=20, font_family="Arial", weight=ft.FontWeight.BOLD)),
                         on_click=add_note)
    remove_note = ft.Button("Delete note", tooltip="Delete the current note",icon=ft.Icons.DELETE_ROUNDED, style=ft.ButtonStyle(
        text_style=ft.TextStyle(size=20, font_family="Arial", weight=ft.FontWeight.BOLD)),
                         on_click=del_note)
    words_text = ft.Text("Word count: ", font_family="Arial",size=25,weight=ft.FontWeight.BOLD)
    title_field = ft.TextField(
        hint_text="Title",
        bgcolor="#F8FAFC",
        min_lines=1,
        max_lines=1,
        text_style=ft.TextStyle(
            color="#1E293B",
            size=15
        ),
        on_change=schedule_auto_save
    )
    search_field = ft.TextField(
        hint_text="Search notes",
        bgcolor="#F8FAFC",
        min_lines=1,
        max_lines=1,
        text_style=ft.TextStyle(
            color="#1E293B",
            size=15
        ),
        on_change=search_notes,
    )
    #saved_text=ft.Text(
    #    "Saved!",
    #    font_family="Arial",
    #    size=25,
    #    weight=ft.FontWeight.BOLD,
    #   visible=False
    #)
    saved_text=ft.Icon(ft.Icons.SAVE_OUTLINED,visible=False)

    font_slider = ft.Slider(
        min=8,
        max=32,
        divisions=12,
        value=16,
        label="{value}",
        on_change=lambda e: (change_font_size(e),schedule_auto_save(e))
    )

    choose_font = ft.Dropdown(
        value="arial",
        options=[
            ft.DropdownOption(key='arial', text="Arial"),
            ft.DropdownOption(key='impact', text="Impact"),
            ft.DropdownOption(key='sans_serif', text="Sans Serif"),
            ft.DropdownOption(key='calibri', text="Calibri"),
            ft.DropdownOption(key='aptos', text="Aptos"),
            ft.DropdownOption(key='times new roman', text="Times New Roman"),
            ft.DropdownOption(key='roboto', text="Roboto"),
        ],
        on_select=lambda e: (change_font(e),schedule_auto_save(e)),
    )

    save_as_txt = ft.Button("Save as txt", icon=ft.Icons.SAVE_AS,tooltip="Save the note as txt", style=ft.ButtonStyle(
        text_style=ft.TextStyle(size=20, font_family="Arial", weight=ft.FontWeight.BOLD)),
                            on_click=save_txt)

    pin = ft.IconButton(icon=ft.Icons.PUSH_PIN_OUTLINED,on_click=pin_note)

    page.add(
        ft.Row(
            [
                nav_rail,
                ft.VerticalDivider(width=1),
                ft.Column(
                    [
                        ft.Container(
                            content=ft.Column([ft.Row([pin,new_note,remove_note,save_btn,save_as_txt]),ft.Row([search_field,choose_font,font_slider])]),
                            padding=10
                        ),
                        title_field,
                        content,
                        ft.Row([words_text,saved_text,]),
                    ],
                    spacing=5,
                    expand=True,
                    horizontal_alignment=ft.CrossAxisAlignment.START
                )
            ],
            expand=True,
            spacing=0
        )
    )
    update_rail()
    update_word_count()

    if visible_notes:
        nav_rail.selected_index = 0
        load_note(0)
    else:
        current_note = None

    page.update()
ft.run(main)