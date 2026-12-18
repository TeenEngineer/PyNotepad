import flet as ft
import json, os, asyncio

if not os.path.exists("notes.json"):
    with open("notes.json", "w", encoding="utf-8") as file:
        json.dump({}, file)

with open("notes.json", "r", encoding="utf-8") as file:
    try:
        notes = json.load(file)
    except json.JSONDecodeError:
        notes = {}

font_size = 16

def main(page: ft.Page):
    global notes
    current_note = next(iter(notes), None)
    last_key=0
    visible_notes = list(notes.keys())

    def update_word_count():
        words_text.value = "Word count: "+str(len(notepad.value.split())) + " Character count: " + str(len(notepad.value)) + " Lines: "+str(len(notepad.value.splitlines()))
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
        on_change=update_word_count,
    )

    content = ft.Container(
        content=notepad,
        expand=True,
        padding=10,
        bgcolor="#F8FAFC",
    )

    def change_note(e):
        nonlocal current_note

        selected = e.control.selected_index
        current_note = visible_notes[selected]

        notepad.value = notes[current_note]["content"]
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

        for key, data in notes.items():
            visible_notes.append(key)

            nav_rail.destinations.append(
                ft.NavigationRailDestination(
                    icon=ft.Icons.NOTE,
                    label=data["title"]
                )
            )

        page.update()

    def search_notes(e):
        query = search_field.value.lower().strip()

        visible_notes.clear()
        nav_rail.destinations.clear()

        for key, data in notes.items():

            title = data["title"]
            content = data["content"]

            if query in title.lower() or query in content.lower():
                visible_notes.append(key)

                preview = content[:15] + (
                    "..." if len(content) > 15 else ""
                )

                nav_rail.destinations.append(
                    ft.NavigationRailDestination(
                        icon=ft.Icons.NOTE,
                        label=title,
                    )
                )

        nav_rail.selected_index = None
        page.update()

    def change_font_size(e):
        global font_size
        font_size = int(e.control.value)

        notepad.text_style = ft.TextStyle(
            size=font_size
        )
        title_field.text_style = ft.TextStyle(
            size=font_size
        )
        search_field.text_style = ft.TextStyle(
            size=font_size
        )

        for btn in [save_btn, new_note, remove_note]:
            btn.style = ft.ButtonStyle(
                text_style=ft.TextStyle(
                    size=font_size,
                    font_family="Arial",
                    weight=ft.FontWeight.BOLD,
                )
            )

        page.update()

    def write_json():
        with open("notes.json", "w", encoding="utf-8") as f:
            json.dump(notes, f, ensure_ascii=False, indent=2)

    def update_dict_indexes():
        global notes
        # Re-assigns keys as "0", "1", "2"... in order
        notes = {str(i): value for i, value in enumerate(notes.values())}

    def load_note(index):
        title = visible_notes[index]

        title_field.value = notes[title]["title"]
        notepad.value = notes[title]["content"]

        update_word_count()
        page.update()

    def save_note(index):
        notes[index]["title"] = title_field.value or "Untitled"
        notes[index]["content"] = notepad.value or ""

        write_json()
        update_rail()

        page.run_task(show_saved)

    def add_note(e):
        notes.update({str(last_key+1): ''})
        update_rail()

    def del_note(e):
        nonlocal current_note

        if current_note not in notes:
            return

        notes.pop(current_note)

        write_json()
        update_rail()

        if notes:
            current_note = next(iter(notes))
            nav_rail.selected_index = 0
            load_note(0)
        else:
            current_note = None
            nav_rail.selected_index = None
            notepad.value = ""
            update_word_count()

        page.update()

        notes.pop(str(current_note), None)
        update_dict_indexes()
        write_json()
        update_rail()

        # Load the previous/first note, or clear the editor if none are left
        if notes:
            current_note = min(current_note, len(notes) - 1)
            nav_rail.selected_index = current_note
            load_note(current_note)
        else:
            current_note = 0
            notepad.value = ""
            page.update()

    def on_keyboard(e: ft.KeyboardEvent):
        if e.ctrl and e.key.lower()=="s":
            save_note(current_note)

    page.on_keyboard_event = on_keyboard

    async def show_saved():
        saved_text.visible = True
        page.update()

        await asyncio.sleep(2)

        saved_text.visible=False
        page.update()

    save_btn = ft.Button("Save",icon= ft.Icons.SAVE,style=ft.ButtonStyle(text_style=ft.TextStyle(size=20,font_family="Arial",weight=ft.FontWeight.BOLD)), on_click=lambda e: save_note(current_note))
    new_note = ft.Button("New note", icon=ft.Icons.NOTE_ADD, style=ft.ButtonStyle(
        text_style=ft.TextStyle(size=20, font_family="Arial", weight=ft.FontWeight.BOLD)),
                         on_click=add_note)
    remove_note = ft.Button("Remove current note", icon=ft.Icons.DELETE_ROUNDED, style=ft.ButtonStyle(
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
        on_change=search_notes,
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
    saved_text=ft.Text(
        "Saved!",
        font_family="Arial",
        size=25,
        weight=ft.FontWeight.BOLD,
        visible=False
    )

    font_slider = ft.Slider(
        min=8,
        max=32,
        divisions=12,
        value=16,
        label="{value}",
        on_change=change_font_size,
    )

    page.add(
        ft.Row(
            [
                nav_rail,
                ft.VerticalDivider(width=1),
                ft.Column(
                    [
                        ft.Container(
                            content=ft.Row([save_btn,new_note,remove_note,search_field,font_slider]),
                            padding=10
                        ),
                        title_field,
                        content,
                        words_text,
                        saved_text,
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
    load_note(0)
    update_word_count()
    page.update()
print(notes)
print(len(notes))
ft.run(main)