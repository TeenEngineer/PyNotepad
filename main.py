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

def main(page: ft.Page):
    global notes
    current_note = next(iter(notes), None)
    last_key=0
    visible_notes = list(notes.keys())

    save_task = None

    async def auto_save():
        await asyncio.sleep(1.5)

        if current_note is None:
            return

        save_note(current_note)
        await show_saved()

    def schedule_auto_save(e):
        nonlocal save_task

        if save_task and not save_task.done():
            save_task.cancel()

        save_task = page.run_task(auto_save)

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
        nonlocal current_note

        selected = e.control.selected_index
        current_note = visible_notes[selected]

        data = notes[current_note]

        title_field.value = notes[current_note]["title"]
        notepad.value = notes[current_note]["content"]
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

        # Sort pinned notes first
        sorted_notes = sorted(
            notes.items(),
            key=lambda item: not item[1].get("is_pinned", False)
        )

        for key, data in sorted_notes:
            visible_notes.append(key)

            # Choose icon depending on pin status
            icon = (
                ft.Icons.PUSH_PIN
                if data.get("is_pinned", False)
                else ft.Icons.NOTE
            )

            nav_rail.destinations.append(
                ft.NavigationRailDestination(
                    icon=icon,
                    label=data["title"]
                )
            )
        if current_note in visible_notes:
            nav_rail.selected_index = visible_notes.index(current_note)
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
        apply_text_style(notepad.text_style.font_family,e.control.value)

    def change_font(e):
        apply_text_style(e.control.value,notepad.text_style.size)

    def write_json():
        with open("notes.json", "w", encoding="utf-8") as f:
            json.dump(notes, f, ensure_ascii=False, indent=2)

    def pin_note(e):
        data = notes[current_note]

        if not data.get('is_pinned',False):
            notes[current_note]['is_pinned'] = True
            e.control.icon=ft.Icons.PUSH_PIN
        else:
            notes[current_note]['is_pinned'] = False
            e.control.icon = ft.Icons.PUSH_PIN_OUTLINED
        update_rail()
        write_json()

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
        notes[index]["title"] = title_field.value or "Untitled"
        notes[index]["content"] = notepad.value or ""
        notes[index]['font'] = notepad.text_style.font_family
        notes[index]['font_size'] = notepad.text_style.size

        write_json()
        update_rail()

        page.run_task(show_saved)

    def save_txt():
        nonlocal current_note
        info_box = ft.AlertDialog(title=ft.Text("Notice"), content=ft.Text("Saved!"))
        file = open(notes[current_note]['title']+".txt",'w')
        file.write(notes[current_note]['content'])
        file.close()
        page.show_dialog(info_box)

    def add_note(e):
        nonlocal last_key, current_note

        last_key = max((int(key) for key in notes), default=-1) + 1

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
        update_rail()

        nav_rail.selected_index = visible_notes.index(new_key)
        load_note(nav_rail.selected_index)

        page.update()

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

    choose_font = ft.Dropdown(
        value="arial",
        options=[
            ft.DropdownOption(key='arial', text="Arial"),
            ft.DropdownOption(key='impact', text="Impact"),
            ft.DropdownOption(key='sans_serif', text="Sans Serif"),
            ft.DropdownOption(key='calibri', text="Calibri"),
            ft.DropdownOption(key='aptos', text="Aptos"),
            ft.DropdownOption(key='times new roman', text="Times New Roman"),
        ],
        on_select=change_font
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
    update_word_count()

    if visible_notes:
        nav_rail.selected_index = 0
        load_note(0)
    else:
        current_note = None

    page.update()
    page.update()
ft.run(main)