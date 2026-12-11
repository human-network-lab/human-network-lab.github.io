---
# A note for the general public about one accepted paper.
# Create with:  hugo new content explained/<year>-<short-name>
# (this makes index.md and index.pl.md together; write both).
title: "{{ replace .Name "-" " " | title }}"
summary: ""            # one sentence, shown in the list
authors: []            # lab members' author ids, e.g. [karolina-finc]
date: {{ .Date }}
draft: true            # set to false when the note is ready
type: post             # notes look like news posts

# The paper this note explains: the path of its page in content/publication,
# e.g. /publication/2026-directed-brain-body-graphs-across-timescales.
# The paper's page then shows an "Explained" button leading here.
publication: ""

image:
  caption: ""
  focal_point: "Center"
  preview_only: false
---

<!-- Plain words, short sentences, no abbreviations without explanation.
     About 600–900 words. Numbers only where they help the reader. -->

## What we asked

## What we did

<!-- Who took part, how many people, what we measured and how. -->

## What we found

## What this does not mean

<!-- One or two sentences on the most likely misreadings of the result. -->

## Why it matters

---

**The paper:** <!-- authors, title, journal, year, link (DOI) -->

**Data and code:** <!-- links, if open -->
