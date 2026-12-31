---
layout: page
title: About the project
permalink: /about/
eyebrow: Project
lede: What this edition contains, how it was made, and how to cite it.
---
{% assign works = site.data.metadata %}
{% assign composers = works | group_by: "composer" | sort: "name" %}
{% assign corpora = works | group_by: "corpus" | sort: "name" %}
{% assign site_link = site.url | append: site.baseurl | append: "/" %}

## What you will find here

The {{ site.title }} is a digital edition of {{ works.size }} musical works, encoded in
[MEI](https://music-encoding.org/) (the Music Encoding Initiative format), by
{{ composers.size }} composers: {% for c in composers %}{{ c.name }} ({{ c.size }}){% unless forloop.last %}; {% endunless %}{% endfor %}.

The works are grouped into {% if corpora.size == 1 %}one corpus{% else %}{{ corpora.size }} corpora{% endif %}:
{% for c in corpora %}*{{ c.name }}* ({{ c.size }} pieces){% unless forloop.last %}, {% endunless %}{% endfor %}.

For each piece you can:

- read the score in your browser, at whatever size you like;
- listen to a MIDI playback at an adjustable tempo;
- download the MEI source file, or a PDF of the score;
- open the MEI file in [mei-friend](https://mei-friend.mdw.ac.at/), a browser-based MEI editor,
  to explore the encoding alongside the notation;
- see the catalog information for the piece: composer, title, editors, number of voices and corpus.

## How it was made

Each piece credits its editors by role: the **score editor** prepared the edition of the music,
and the **MEI editor** encoded it in MEI. A piece may have several people in either role.
Catalog information for every piece is kept in one spreadsheet (a CSV file),
and that spreadsheet drives the site: each row becomes a piece page, and the catalog,
search filters and statistics on the home page are all built from it.

The site is a static website, built with [Jekyll](https://jekyllrb.com/) and hosted on
[GitHub Pages](https://pages.github.com/). It needs no server, database or user
accounts. Everything happens in your browser:

- [Verovio](https://www.verovio.org/) renders the MEI files as notation;
- [html-midi-player](https://github.com/cifkao/html-midi-player) plays MIDI generated from the same files;
- [jsPDF](https://github.com/parallax/jsPDF) and [svg2pdf.js](https://github.com/yWorks/svg2pdf.js) produce the downloadable PDFs.

The **Open MEI with mei-friend** button on each piece page hands the file's public address to
[mei-friend](https://mei-friend.mdw.ac.at/), developed at the mdw – University of Music and
Performing Arts Vienna, which loads it directly from this site.

## Source of the metadata {#metadata-source}

The catalog information for every piece (composer, title, score and MEI editors,
filename, number of voices and corpus) is maintained in a shared Google Sheet,
which anyone can view:

> [View the metadata spreadsheet]({{ site.metadata_sheet_url }})

Each time the site is rebuilt, the latest version of the sheet is downloaded,
checked (for example, that every row has a matching MEI file), and saved to the
project repository as
[`_data/metadata.csv`]({{ site.repository_url }}/blob/dev/_data/metadata.csv).
The website is built from that saved copy, so the repository's history records
every change to the catalog. If the sheet ever fails these checks, the site keeps
using the last good copy.

You can also download the sheet directly as a
[CSV file]({{ site.metadata_sheet_csv_url }}) for use in a spreadsheet program,
or in Python with pandas: `pd.read_csv(url)`.

## Source code and data

All MEI files, the catalog spreadsheet and the code for this site are openly available
in the project's GitHub repository:

> [{{ site.repository_url | remove: "https://" }}]({{ site.repository_url }})

There you can browse or download the encodings in bulk, see how the site is built,
and report errors or suggest corrections by
[opening an issue]({{ site.repository_url }}/issues).

## How to cite {#how-to-cite}

To cite the edition as a whole:

> {{ site.project_editor_inverted }}, ed. *{{ site.title }}*. {{ site.project_year }}–.
> [{{ site_link }}]({{ site_link }}).

To cite a single piece, give its composer, title and editors, then the edition. For example:

{% assign ex_score = works[0].score_editor | split: ";" %}{% assign ex_mei = works[0].mei_editor | split: ";" %}
> {{ works[0].composer }}. "{{ works[0].title | strip }}." Edited by {% include name-list.html names=ex_score %}.
> MEI encoding by {% include name-list.html names=ex_mei %}.
> In *{{ site.title }}*, edited by {{ site.project_editor }}. {{ site.project_year }}–.
> {{ site_link }}works/{{ works[0].filename | split: '.' | first }}/.

Each piece page shows a ready-made citation like this one beneath its catalog information.

BibTeX for the edition:

```bibtex
@misc{mei_music_archive,
  editor       = { {{- site.project_editor -}} },
  title        = { {{- site.title -}} },
  year         = { {{- site.project_year -}} },
  howpublished = {\url{ {{- site_link -}} }},
  note         = {Source: \url{ {{- site.repository_url -}} }}
}
```
