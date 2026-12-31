---
layout: page
title: How to use this site
permalink: /help/
eyebrow: Guide
lede: Finding pieces in the catalog, and viewing, playing and downloading scores.
---

## Finding pieces

### Corpus at a glance

The top of the [catalog]({{ '/' | relative_url }}) gives totals for the collection:
how many pieces there are, and how many belong to each composer, corpus and number of voices.
**Click any entry in these lists** (for example *2 voices*) to show only those pieces in the catalog.

### Searching and filtering

The **Search the catalog** panel offers:

- **Title or keyword**: type any word from a title, composer, editor's name or corpus.
  Results update as you type. Accents don't matter: *bartok* finds *Bártok*.
  Several words narrow the results: *invention minor* finds pieces whose details contain both words.
- **Composer**, **Corpus**, **Number of voices**, **Score editor** and **MEI editor**: choose a value
  to limit the list. The number after each option shows how many pieces have it.
  A piece can have several editors in each role; choosing one person finds every piece they
  worked on in that role, alone or with others.

- **Date**: drag the two handles of the slider, or type years in the boxes at either end, to
  show pieces from a span of years. A piece counts if its date falls at least partly in the range,
  so a piece dated *1540–1550* appears for *1545–1600*, and *ca. 1500* (treated as roughly
  1490–1510) appears for *1505–1520*. Undated pieces are hidden once you narrow the range.
  Click a century under **By century** to jump to it.

All the filters work together. The line under the search panel shows how many pieces
match (for example *Showing 12 of 47 pieces*). Use **Clear filters** to start again.

### Sorting

Click a column heading in the catalog table (Title, Composer, Voices, Corpus, Score editor or MEI editor)
to sort by it. Click again to reverse the order. An arrow marks the sorted column.

### Sharing a search

The address in your browser updates as you filter, so you can bookmark a search or send it to
someone. For example, this link shows only Morley's pieces:
[{{ '/' | relative_url }}?composer=Morley%2C+Thomas]({{ '/' | relative_url }}?composer=Morley%2C+Thomas).

## Viewing a piece

Click a title in the catalog to open that piece's page.

### Catalog information

The box at the top of the page shows all the information recorded for the piece:
composer, title, score editor(s), MEI editor(s), MEI file, number of voices and corpus.
Click a composer, editor, number of voices or corpus to return to the catalog showing all
pieces that share it.
A suggested citation for the piece appears below.

### Reading the score

- **Notation size** changes how large the music is drawn. Larger notation spreads the piece over more pages.
- If the piece runs to more than one page, use **← Prev** and **Next →** above the score to turn pages.

### Listening

Press play on the player above the score to hear a MIDI version of the piece.
**Tempo** speeds playback up or slows it down (100% is the tempo given in the encoding).
The first playback can take a moment while the instrument sounds load.

### Downloading

- **Download MEI** saves the encoded source file, for use in notation software or for analysis
  (for example with [music21](https://web.mit.edu/music21/) or
  [CRIM Intervals](https://github.com/HCDigitalScholarship/intervals)).
- **Download PDF** makes a printable PDF of the full score at a standard page size.
  This happens in your browser and may take a few seconds for longer pieces.
- **Open MEI with mei-friend** opens the encoding in [mei-friend](https://mei-friend.mdw.ac.at/),
  a browser-based MEI editor, in a new tab. You can view the score and the MEI code side by side
  and make changes there. Your edits stay in mei-friend; they don't change this archive.

## Tips and troubleshooting

- The site works best in a current version of Chrome, Firefox, Safari or Edge.
- If a score shows *Loading notation…* for a long time, reload the page. The notation software
  is downloaded the first time you open a piece, and later pieces open faster.
- If you find an error in a score or in the catalog information, please
  [report it on GitHub]({{ site.repository_url }}/issues).
  See [About the project]({{ '/about/' | relative_url }}) for more on the edition and how to cite it.
