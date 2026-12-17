import flet as ft
import json, os

if not os.path.exists("notes.json"):
    with open("notes.json", "w", encoding="utf-8") as file:
        json.dump({}, file)

with open("notes.json", "r", encoding="utf-8") as file:
    try:
        notes = json.load(file)
    except json.JSONDecodeError:
        notes = {}

def main(page: ft.Page):
    global notes
    current_note=1
    last_key=0
    visible_notes = list(notes.keys())
    page.window.width=1400

    def update_word_count():
        words_text.value = "Word count: "+str(len(notepad.value.split()))
        page.update()

    notepad = ft.TextField(
        bgcolor="#F8FAFC",
        border=ft.InputBorder.NONE,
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

        notepad.value = notes[current_note]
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
        nonlocal last_key
        nav_rail.destinations.clear()
        for title, text in notes.items():
            preview = text[:15] + ("..." if len(text) > 15 else "")

            nav_rail.destinations.append(
                ft.NavigationRailDestination(
                    icon=ft.Icons.NOTE,
                    label=preview,
                )
            )
        last_key=len(notes)-1
        page.update()

    def search_notes(e):
        query = search_field.value.lower().strip()

        visible_notes.clear()
        nav_rail.destinations.clear()

        for title, text in notes.items():
            if query in title.lower() or query in text.lower():
                visible_notes.append(title)

                preview = text[:15] + (
                    "..." if len(text) > 15 else ""
                )

                nav_rail.destinations.append(
                    ft.NavigationRailDestination(
                        icon=ft.Icons.NOTE,
                        label=preview,
                    )
                )

        nav_rail.selected_index = None
        page.update()

    def write_json():
        with open("notes.json", "w", encoding="utf-8") as f:
            json.dump(notes, f, ensure_ascii=False, indent=2)

    def update_dict_indexes():
        global notes
        # Re-assigns keys as "0", "1", "2"... in order
        notes = {str(i): value for i, value in enumerate(notes.values())}

    def load_note(index):
        title = list(notes.keys())[index]
        notepad.value = notes[title]
        update_word_count()
        page.update()

    def save_note(index):
        global file
        notes[str(index)]=notepad.value
        write_json()
        update_rail()

    def add_note(e):
        notes.update({str(last_key+1): ''})
        update_rail()

    def del_note(e):
        nonlocal current_note
        if not notes:
            return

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

    save_btn = ft.Button("Save",icon= ft.Icons.SAVE,style=ft.ButtonStyle(text_style=ft.TextStyle(size=20,font_family="Arial",weight=ft.FontWeight.BOLD)), on_click=lambda e: save_note(current_note))
    new_note = ft.Button("New note", icon=ft.Icons.NOTE_ADD, style=ft.ButtonStyle(
        text_style=ft.TextStyle(size=20, font_family="Arial", weight=ft.FontWeight.BOLD)),
                         on_click=add_note)
    remove_note = ft.Button("Remove current note", icon=ft.Icons.DELETE_ROUNDED, style=ft.ButtonStyle(
        text_style=ft.TextStyle(size=20, font_family="Arial", weight=ft.FontWeight.BOLD)),
                         on_click=del_note)
    words_text = ft.Text("Word count: ", font_family="Arial",size=25,weight=ft.FontWeight.BOLD)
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

    page.add(
        ft.Row(
            [
                nav_rail,
                ft.VerticalDivider(width=1),
                ft.Column(
                    [
                        ft.Container(
                            content=ft.Row([save_btn,new_note,remove_note,words_text,search_field]),
                            padding=10
                        ),
                        content
                    ],
                    spacing=5,
                    expand=True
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