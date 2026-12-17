# Part of PSP-Journal Pro. Copyright (C) 2026 Mahir Hassan. All rights reserved.
# Not covered by the licence of the files outside this folder.
"""The jobs that are the Pro version's: a catalog from a listing, and a comic.

:func:`pspjournal.pipeline.run_job` hands them over.  Each asks first whether
Raven Suite Pro is on for this computer (:mod:`.entitlement`), before anything
is fetched or converted.
"""

from __future__ import annotations

from pathlib import Path
from typing import Callable, Optional

from bs4 import BeautifulSoup

from pspjournal.ao3 import AO3Error
from pspjournal.bundle import BundleOptions
from pspjournal.fetch import Fetcher
from pspjournal.pipeline import CatalogResult, ComicResult, ProRequiredError

from .catalog import (DEFAULT_PAGES, Catalog, build_catalog, looks_like_listing, parse_listing,
                      write_catalog)
from .comic import is_comic_folder, open_comic
from .comicpack import ComicOptions, write_comic
from .entitlement import catalogs_allowed, comics_allowed, pro_message

__all__ = ["run_listing", "run_saved_listing", "run_comic"]

StatusCallback = Callable[[str], None]
Keep = Callable[[Callable[[Path], CatalogResult]], CatalogResult]


def _require_catalogs() -> None:
    if not catalogs_allowed():
        raise ProRequiredError(pro_message())


def _require_comics() -> None:
    if not comics_allowed():
        raise ProRequiredError(pro_message("Manga and webtoons"))


def _save_catalog(catalog: Catalog, out_root: Path, options: BundleOptions,
                  say: StatusCallback) -> CatalogResult:
    result = write_catalog(catalog, out_root, options.ascii_punctuation)
    say(f"Saved the catalog “{result.name}” ({result.works} works).")
    return result


def run_listing(listing: str, fetcher: Optional[Fetcher], pages: Optional[int],
                options: BundleOptions, say: StatusCallback,
                on_progress: Optional[Callable[[int, int], None]], keep: Keep) -> CatalogResult:
    """Read up to ``pages`` pages of the listing and write a catalog.  ``keep``
    writes it where catalogs go: on the PSP, or on the computer if that fails."""
    _require_catalogs()
    fetcher = fetcher or Fetcher(on_status=say)
    catalog = build_catalog(listing, fetcher, pages or DEFAULT_PAGES, on_status=say,
                            on_progress=on_progress)
    return keep(lambda root: _save_catalog(catalog, root, options, say))


def run_saved_listing(html: bytes, options: BundleOptions, say: StatusCallback,
                      keep: Keep) -> Optional[CatalogResult]:
    """A listing page saved from the browser makes a catalog, one page long.
    None when the page is no listing."""
    # (the quick look first: a long story is not parsed twice to find out)
    if b"blurb" in html and b'id="workskin"' not in html and b'id="preface"' not in html:
        soup = BeautifulSoup(html, "html.parser")
        if looks_like_listing(soup):
            _require_catalogs()
            page = parse_listing(soup)
            catalog = Catalog(page.title, "", page.blurbs, total=page.total, pages=1,
                              skipped=page.skipped, complete=not page.next_url)
            return keep(lambda root: _save_catalog(catalog, root, options, say))
    return None


def run_comic(path: Path, comics_root: Path, options: Optional[ComicOptions], say: StatusCallback,
              on_progress: Optional[Callable[[int, int], None]],
              still_there: Optional[Callable[[], bool]]) -> ComicResult:
    """Convert the comic in ``path`` (a CBZ file or a folder) into ``comics_root``."""
    if path.is_dir() and not is_comic_folder(path):
        raise AO3Error(f"No pictures were found in the folder {path.name}. A folder "
                       "is read as a comic: pictures, or folders or CBZ files of them.")
    _require_comics()
    try:
        with open(path, "rb") as fh:
            head = b"" if path.is_dir() else fh.read(8)
    except OSError:
        head = b""
    if head.startswith(b"Rar!") or head.startswith(b"7z\xbc\xaf"):
        raise AO3Error(f"{path.name} is a RAR or 7z archive (CBR, CB7). PSP-Journal reads CBZ: "
                       "unpack it and add the folder, or pack it again as a zip.")
    comic = open_comic(path)
    try:
        if still_there is not None and not still_there():
            raise AO3Error("The PSP is no longer connected: connect it and add the comic again.")
        say("Converting the pictures for the PSP...")
        try:
            result = write_comic(comic, comics_root, options, on_progress=on_progress, on_status=say)
        except OSError as exc:
            raise AO3Error(f"Could not write to {comics_root}: {exc.strerror or exc}") from exc
    finally:
        comic.close()
    how = {"down": "read downwards", "rtl": "pages from right to left",
           "ltr": "pages from left to right"}[result.reading]
    say(f"Saved “{result.title}” ({result.chapters} chapter{'s' if result.chapters != 1 else ''}, "
        f"{result.pages:,} pages, {result.size / 1e6:.1f} MB; {how}).")
    return result
