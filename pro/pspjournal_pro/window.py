# Part of PSP-Journal Pro. Copyright (C) 2026 Mahir Hassan. All rights reserved.
# Not covered by the licence of the files outside this folder.
"""What the Pro version adds to the window (pspjournal/gui.py): a button for
a comic's folder, and two choices under the others."""

from __future__ import annotations

from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk

from pspjournal import gui
from pspjournal.pipeline import Job

from .catalog import DEFAULT_PAGES, WORKS_PER_PAGE
from .comicpack import ComicOptions

__all__ = ["add_folder_button", "add_options", "job_options"]

# How much of a listing a catalog takes: AO3 shows twenty works to a page,
# and every page is one request.
CATALOG_PAGES = (1, 2, 5, 10, 25)

# How a comic is read: what is asked of the converter, and how it is said.
READINGS = [("", "As its pictures say"), ("down", "Downwards (webtoon)"),
            ("rtl", "Right to left (manga)"), ("ltr", "Left to right")]


def _pages_label(pages: int) -> str:
    return f"{pages * WORKS_PER_PAGE} works"


def job_options(settings) -> dict:
    """What :func:`pspjournal.pipeline.run_job` is given for the choices made here."""
    return {"pages": int(settings["catalog_pages"] or DEFAULT_PAGES),
            "comic_options": ComicOptions(reading=str(settings["comic_reading"] or ""))}


def add_folder_button(app, buttons, look, column: int) -> None:
    # a comic is often a folder: of pictures, or of chapters
    look.button(buttons, "Add folder…", lambda: import_folder(app), width=100
                ).grid(row=0, column=column, padx=(8, 0))


def import_folder(app) -> None:
    """A comic that is a folder: of pictures, or of chapters (folders, or CBZ files)."""
    if app._busy() or app._no_psp():
        return
    name = filedialog.askdirectory(
        title="Choose a comic's folder: its pictures, or a folder or CBZ file for each chapter")
    if name:
        job, books = Job(label=Path(name).name, file=Path(name)), app._books_dir
        app._run(lambda: app._download_worker([job], books))


def add_options(app, options, look, row: int) -> None:
    """The two rows, from ``row`` on, under the window's other choices."""

    def set_size(choice: str) -> None:
        for pages in CATALOG_PAGES:
            if _pages_label(pages) == choice:
                app.settings["catalog_pages"] = pages

    def set_reading(choice: str) -> None:
        app.settings["comic_reading"] = next((key for key, label in READINGS if label == choice), "")

    # a link to a tag, a search or bookmarks makes a catalog: how much of the listing to take
    size = ctk.CTkFrame(options, fg_color="transparent")
    size.grid(row=row, column=0, columnspan=2, sticky="ew")
    size.grid_columnconfigure(0, weight=1)
    ctk.CTkLabel(size, text="A catalog takes a listing's first", text_color=gui.TEXT, anchor="w",
                 font=look.text(13), height=30).grid(row=0, column=0, sticky="ew")
    pages = int(app.settings["catalog_pages"] or DEFAULT_PAGES)
    app.catalog_size = look.menu(size, [_pages_label(n) for n in CATALOG_PAGES],
                                 set_size, width=112, height=26)
    app.catalog_size.set(_pages_label(pages if pages in CATALOG_PAGES else DEFAULT_PAGES))
    app.catalog_size.grid(row=0, column=1, sticky="e")
    # a comic's pictures usually say how it is read; this is for one whose pictures do not
    reading = ctk.CTkFrame(options, fg_color="transparent")
    reading.grid(row=row + 1, column=0, columnspan=2, sticky="ew")
    reading.grid_columnconfigure(0, weight=1)
    ctk.CTkLabel(reading, text="A comic is read", text_color=gui.TEXT, anchor="w",
                 font=look.text(13), height=30).grid(row=0, column=0, sticky="ew")
    app.comic_reading = look.menu(reading, [label for _, label in READINGS],
                                  set_reading, width=176, height=26)
    app.comic_reading.set(dict(READINGS).get(app.settings["comic_reading"], READINGS[0][1]))
    app.comic_reading.grid(row=0, column=1, sticky="e")
