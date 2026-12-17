<!-- Part of PSP-Journal Pro. Copyright (C) 2026 Mahir Hassan. All rights reserved.
     Not covered by the licence of the files outside this folder. -->

# File formats of the Pro version (comics: version 2; catalogs)

What the Pro version writes to the Memory Stick beside the stories
(docs/FORMAT.md has those, and `requests.txt`):

```
PSP/GAME/PSPJournal/
├── comics/                comics, one folder each        downloader → reader
│   └── Paper_Lanterns/
│       ├── meta.txt       details and the chapter list
│       ├── about.txt      "About this comic" page
│       ├── c001.pjc       chapters: pictures made ready for the screen
│       ├── …
│       └── save.dat       written by the reader: your place in the comic
├── catalog/               works to browse, one file per listing   downloader → reader
│   └── Works_in_Lighthouses.txt
```

## Comics

A comic (a manga, a manhwa, a manhua, a webtoon) is a folder in `comics/`,
named as a story folder is. All the work on its pictures is done on the
computer: the PSP never opens a big picture and never scales one.

```
comics/Paper_Lanterns/
├── meta.txt       details and the chapter list
├── about.txt      the "About this comic" page, in the markup of a chapter of text
├── c001.pjc       a chapter: its pages, scaled and cut for the screen
├── c002.pjc
└── save.dat       written by the reader: your place in the comic
```

### meta.txt of a comic

Written like a story's, with these keys:

```
format: 2
kind: comic
title: Paper Lanterns
author: …
reading: rtl
pages: 9
chapters: 2
source: folder
downloaded: 2026-12-15
summary: …

[chapters]
c001.pjc<TAB>6<TAB>The Lantern
c002.pjc<TAB>3<TAB>The River
```

* `reading` says how the comic is read: `down` (one unbroken strip: a
  webtoon), `rtl` (pages, from right to left: a manga) or `ltr` (pages, from
  left to right).
* `source` is `cbz` or `folder`.
* A chapter row is `file name`, `pages`, `title`. Chapter files are named
  `cNNN.pjc`.
* The reader takes a folder for a comic only in `comics/`, and only with
  `kind: comic`; a story only in `books/`. A reader older than 2.0 never
  looks into `comics/`.

### Chapter files (.pjc)

One file holds a chapter. Every page is in it three times, once for each way
the reader shows a comic, as JPEG pictures no larger than the PSP's screen
(480×272):

| | |
| --- | --- |
| **the tall strip** | For vertical reading, the PSP held sideways with its left end down. Every page 272 wide, one under the other, with 4 rows of dark grey between two pages (none in a webtoon). The strip is cut every 480 rows, and each piece is stored turned a quarter clockwise: the reader copies it to the screen as it is. The first row of a piece is its right-hand column, and the left edge of the page its top row. The last piece is as wide as what is left of the strip. |
| **the wide strip** | For full width, the PSP held as usual. Every page 480 wide, one under the other, with 6 rows between two pages (none in a webtoon), cut every 272 rows. The last piece is as high as what is left. |
| **whole pages** | For two pages side by side. Every page scaled to fit the screen: at most 480 wide and 272 high. A webtoon has none. |

Numbers are little-endian.

| Offset | Type | Field |
| --- | --- | --- |
| 0 | 4 bytes | `"PJC1"` |
| 4 | u16, u16 | 480, 272: the screen the pictures are made for |
| 8 | u32 | pages |
| 12 | u32 | height of the tall strip, in rows |
| 16 | u32 | height of the wide strip, in rows |
| 20 | u32 | whole pages: the number of pages, or 0 in a webtoon |
| 24 | u32 | flags: 1 the chapter is one strip (a webtoon), 2 it is read from right to left |
| 28 | u32 | reserved |

Then, for each page, 24 bytes:

| Offset | Type | Field |
| --- | --- | --- |
| 0 | u32, u32 | its first row and its height in the tall strip |
| 8 | u32, u32 | its first row and its height in the wide strip |
| 16 | u16, u16 | its width and height as a whole page (0 in a webtoon) |
| 20 | u16 | marks: 1 and 2 the first and the second half of one picture of two facing pages, 4 a cover |
| 22 | u16 | reserved |

Then, for each picture, 8 bytes: `u32` its offset in the file and `u32` its
length. The pictures of the tall strip come first (one for every 480 rows,
rounded up), then those of the wide strip (one for every 272 rows), then the
whole pages. The pictures themselves follow.

* A picture is a baseline JPEG (not progressive): greyscale where the page
  is grey, otherwise colour with the colour halved both ways (4:2:0).
* Pages follow one another in both strips, and never overlap. In a webtoon
  a "page" is one of the pictures the strip was made from.
* A picture of two facing pages is cut into the two, in the order they are
  read, unless most of the book is such pictures. Side by side, the reader
  shows the two halves together; a cover, and a page wider than half the
  screen, alone.
* The reader refuses a file whose tables do not agree with each other or
  with the file's size, and shows a blank for a picture that is not a JPEG of
  the size the tables give it.

### save.dat of a comic

The same 32 bytes as in a story. The offset is a row of the wide strip, the
one at the top of the screen (in whichever way the comic was being read), so
a bookmark made in one way of reading opens in another.

## Catalogs

A catalog is what one AO3 listing (a tag, a search, someone's bookmarks, a
series, an author's works) said about its works: enough to choose from on
the PSP, without any of the stories themselves. It is a single text file in
`catalog/`, named after the listing like a story folder is named after its
title, and costs one to two kilobytes per work.

```
format: 1
name: Works in Lighthouses
source: https://archiveofourown.org/tags/Lighthouses/works
updated: 2026-12-03
works: 2
total: 47

{work=4000000001}
title: The Keeper of Harrow Point
author: PSP-Journal sample
fandom: Original Work
words: 1018
chapters: 3/3
kudos: 128

{h1}{center}The Keeper of Harrow Point

{center}by PSP-Journal sample

{hr}

{h3}Summary

{quote}A new keeper, an old lamp, and a signal nobody has sent in forty years.

{b}Tags: {/b}Lighthouses, Slow Burn

{work=4000000002}
title: Salt and Signal Fires
…
```

* The file starts with `key: value` lines about the catalog. `name` is what
  the reader lists it as (without one, the file name is used). `works` is
  the number of works in the file and `total` the number in the whole
  listing on AO3, which is larger when only its first pages were read.
  `source` is the listing's address; the downloader uses it to replace the
  file when the listing is read again. A catalog made from pages saved in a
  browser has none: there, each page imported adds its works to the file of
  that name.
* A work starts at a line that is exactly `{work=N}`, where `N` is AO3's
  number for the work.
* The `key: value` lines that follow, up to the first blank line, are what
  the reader shows in its list: `title`, `author`, `fandom`, `words`,
  `chapters` (as AO3 writes it: `3/3`, `7/?`) and `kudos`. All are optional
  and unknown keys are ignored.
* Everything from there to the next `{work=N}` line, or the end of the file,
  is the work's **page**: text in the [chapter markup](#chapter-files), with
  the summary, the tags and the numbers. No line of a page can be mistaken
  for the start of a work, because a brace in text is written `{{`.

The reader reads a catalog once to build its list, remembering for each work
where its page starts and ends, and then shows a page with the same code
that shows a chapter, pointed at that range of bytes. It reads at most 100
catalogs of at most 2,000 works each.
