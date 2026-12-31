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
- see the catalog information for the piece: composer, title, editor, number of voices and corpus.

## How it was made

Each piece was encoded as an MEI file, prepared by the editor named on its page.
Catalog information for every piece is kept in one spreadsheet (a CSV file),
and that spreadsheet drives the site: each row becomes a piece page, and the catalog,
search filters and statistics on the home page are all built from it.

The site is a static website, built with [Jekyll](https://jekyllrb.com/) and hosted on
[GitHub Pages](https://pages.github.com/). It needs no server, database or user
accounts. Everything happens in your browser:

- [Verovio](https://www.verovio.org/) renders the MEI files as notation;
- [html-midi-player](https://github.com/cifkao/html-midi-player) plays MIDI generated from the same files;
- [jsPDF](https://github.com/parallax/jsPDF) and [svg2pdf.js](https://github.com/yWorks/svg2pdf.js) produce the downloadable PDFs.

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

To cite a single piece, give its composer, title and editor, then the edition. For example:

> {{ works[0].composer }}. "{{ works[0].title | strip }}." Edited by {{ works[0].editor }}.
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
