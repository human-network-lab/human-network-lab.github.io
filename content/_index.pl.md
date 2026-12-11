---
# Leave the homepage title empty to use the site title
title:
date: 2022-10-24
type: landing

sections:
  - block: slider
    content:
      slides:
        - title: Human Network Lab
          content: Badamy mózg i ciało człowieka jako jedną sieć.
          align: left
          background:
            image:
              filename: hero-glow.jpg
            position: right center
            color: '#2c1f14'
    design:
      slide_height: '520px'
      is_fullscreen: false
      loop: false
      interval: 4000

  - block: markdown
    content:
      title:
      subtitle:
      text: |
        <div style="max-width: 700px; margin: 1.5rem auto; text-align: center;">
          <p style="font-size: 1.25rem; font-style: italic; line-height: 1.6;">
            &bdquo;Człowiek staje się twórczy, czy jest artystą, czy naukowcem, gdy odnajduje nową jedność w różnorodności natury. Dokonuje tego, dostrzegając podobieństwo między rzeczami, których wcześniej nie uważano za podobne.&rdquo;
          </p>
          <p style="margin-top: 0.75rem; opacity: 0.7;">
            — Jacob Bronowski, &bdquo;The Creative Process&rdquo;, <em>Scientific American</em> (1958), tłum. własne
          </p>
        </div>
    design:
      columns: '1'

  - block: markdown
    content:
      title: Badania
      text: |
        <div class="hnl-topics">
          <a class="hnl-topic" href="./research/#brain-network-reorganization">
            <img src="/media/research/brain-network-reorganization-glow-3.png" alt="" width="110" height="110" loading="lazy">
            <span>Jak zmieniają się sieci mózgu</span>
          </a>
          <a class="hnl-topic" href="./research/#brain-body-interaction">
            <img src="/media/research/brain-body-interaction-glow-3.png" alt="" width="110" height="110" loading="lazy">
            <span>Interakcje mózgu i ciała</span>
          </a>
          <a class="hnl-topic" href="./research/#polyrhythms">
            <img src="/media/research/polyrhythms-glow-3.png" alt="" width="110" height="110" loading="lazy">
            <span>Polirytmia w człowieku i w świecie</span>
          </a>
          <a class="hnl-topic" href="./research/#flow-state">
            <img src="/media/research/flow-state-glow-3.png" alt="" width="110" height="110" loading="lazy">
            <span>Stan flow</span>
          </a>
          <a class="hnl-topic" href="./research/#stress-and-resilience">
            <img src="/media/research/stress-and-resilience-glow-3.png" alt="" width="110" height="110" loading="lazy">
            <span>Stres i odporność psychiczna</span>
          </a>
        </div>
        <p class="hnl-more"><a href="./research/">Poznaj nasze badania ›</a></p>
    design:
      columns: '1'
      css_class: hnl-home-research

  - block: collection
    content:
      title: Aktualności
      subtitle:
      text:
      count: 5
      filters:
        author: ''
        category: ''
        exclude_featured: false
        publication_type: ''
        tag: ''
      offset: 0
      order: desc
      page_type: post
    design:
      view: compact
      columns: '1'
  
  - block: collection
    content:
      title: Najnowsze publikacje
      text: ""
      count: 5
      filters:
        folders:
          - publication
    design:
      view: citation
      columns: '1'

  - block: markdown
    content:
      title:
      subtitle:
      text: |
        <div class="hnl-partners" style="max-width: 900px; margin: 0 auto;">
          <p style="text-align: center; font-size: 0.8rem; letter-spacing: 0.08em; text-transform: uppercase; opacity: 0.55; margin-bottom: 2rem;">
            Jesteśmy częścią
          </p>
          <div style="display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 3.5rem;">
            <a href="https://www.umk.pl/" target="_blank" rel="noopener" style="display: inline-flex; align-items: center; opacity: 0.85; transition: opacity 0.2s;" onmouseover="this.style.opacity=1" onmouseout="this.style.opacity=0.85">
              <img src="/media/logos/umk.png" alt="Uniwersytet Mikołaja Kopernika w Toruniu" width="147" height="56" style="height: 56px; width: 147px; max-width: none; flex-shrink: 0;">
            </a>
            <a href="https://idub.umk.pl/" target="_blank" rel="noopener" style="display: inline-flex; align-items: center; opacity: 0.85; transition: opacity 0.2s;" onmouseover="this.style.opacity=1" onmouseout="this.style.opacity=0.85">
              <img src="/media/logos/idub.png" alt="Inicjatywa Doskonałości – Uczelnia Badawcza" width="56" height="80" style="height: 80px; width: 56px; max-width: none; flex-shrink: 0;">
            </a>
            <a href="https://yufe.eu/" target="_blank" rel="noopener" style="display: inline-flex; align-items: center; opacity: 0.85; transition: opacity 0.2s;" onmouseover="this.style.opacity=1" onmouseout="this.style.opacity=0.85">
              <img src="/media/logos/yufe.webp" alt="Young Universities for the Future of Europe" width="170" height="44" style="height: 44px; width: 170px; max-width: none; flex-shrink: 0;">
            </a>
          </div>
        </div>
    design:
      columns: '1'
---
