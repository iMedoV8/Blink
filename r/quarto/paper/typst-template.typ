// The report's look: plain academic, with Blink's navy and the eye logo (specs/032-final-report).
#let navy = rgb("#111927")
#let soft = rgb("#4A5869")
#let hair = rgb("#C9D1DC")

// The small eye in the page header
#let blink-eye(width: 15pt, colour: navy) = {
  let u = width / 34
  let pt(x, y) = (x * u, y * u)
  let disc(x, y, r, ..style) = place(dx: (x - r) * u, dy: (y - r) * u, circle(radius: r * u, ..style))
  box(width: width, height: 22 * u, {
    disc(17, 11, 5.2, fill: colour)
    disc(18.8, 9.2, 1.1, fill: white)
    place(curve(stroke: (paint: colour, thickness: 2 * u, join: "round"),
      curve.move(pt(2, 11)), curve.cubic(pt(8, 1), pt(26, 1), pt(32, 11)),
      curve.cubic(pt(26, 21), pt(8, 21), pt(2, 11)), curve.close(mode: "straight")))
  })
}

#let article(title: none, subtitle: none, course: none, team: none, date: none,
             note: none, doc) = {
  set document(title: title)
  set text(font: "Libertinus Serif", size: 11pt, lang: "en", region: "GB")
  set par(justify: true, leading: 0.68em, spacing: 1.15em)
  set page(
    paper: "a4", margin: (x: 2.5cm, top: 2.6cm, bottom: 2.3cm), numbering: "1",
    header: context if counter(page).get().first() > 1 {
      set text(size: 9pt, fill: soft)
      grid(columns: (auto, 1fr), align: (left + horizon, right + horizon), column-gutter: 5pt,
        box(baseline: 2pt, blink-eye(width: 15pt, colour: soft)) + h(5pt) + [Blink], [Final report])
      v(-5pt)
      line(length: 100%, stroke: 0.5pt + hair)
    },
    footer: context if counter(page).get().first() > 1 {
      align(center, text(size: 9pt, fill: soft, counter(page).display("1")))
    },
  )
  set heading(numbering: "1.1")
  show heading: set text(fill: navy)
  show heading: set par(justify: false)
  show heading.where(level: 1): set text(size: 18pt)
  show heading.where(level: 2): set text(size: 13.5pt)
  show heading.where(level: 3): set text(size: 11.5pt)
  show heading.where(level: 1): set block(above: 2.1em, below: 0.95em)
  show heading.where(level: 2): set block(above: 1.6em, below: 0.8em)
  show heading.where(level: 3): set block(above: 1.3em, below: 0.7em)
  show link: set text(fill: rgb("#24406B"))
  show raw: set text(font: "DejaVu Sans Mono", size: 0.86em)
  show raw: it => text(fill: navy, it.text)

  // Tables: three rules, no boxes
  set table(inset: (x: 5pt, y: 4.2pt),
            stroke: (x, y) => if y == 1 { (top: 0.5pt + navy) } else if y > 1 { (top: 0.3pt + hair) })
  show table: it => block(stroke: (top: 1pt + navy, bottom: 1pt + navy), it)
  show table: set text(size: 9.5pt)
  show table: set par(justify: false, leading: 0.55em)
  show table.cell.where(y: 0): strong
  show figure: set block(above: 1.4em, below: 1.5em)
  // Pictures may move to the top or bottom of a page, so they leave no gaps in the text
  show figure.where(kind: "quarto-float-fig"): set figure(placement: auto)
  set place(clearance: 1.6em)
  show figure.caption: it => block(width: 94%, {
    set text(size: 9.5pt); set par(justify: false, leading: 0.55em)
    align(center)[#strong[#it.supplement #context it.counter.display(it.numbering).] #it.body]
  })

  // Cover
  {
    set par(justify: false)
    v(3.2cm)
    align(center, {
      text(size: 44pt, weight: "bold", fill: navy)[Blink]
      v(0.7cm)
      line(length: 62%, stroke: 1pt + navy)
      v(0.5cm)
      text(size: 20pt, weight: "bold", fill: navy, title)
      v(0.1cm)
      text(size: 13pt, fill: soft, subtitle)
      v(0.5cm)
      line(length: 62%, stroke: 1pt + navy)
      v(1.5cm)
      text(size: 13pt)[Final project report]
      v(-0.15cm)
      text(size: 13pt, course)
      v(1.3cm)
      team
      v(1.2cm)
      text(size: 12pt, date)
    })
    place(bottom + center, text(size: 9.5pt, fill: soft, note))
    pagebreak()
  }
  doc
}

#let contents() = {
  show outline.entry.where(level: 1): set block(above: 0.95em)
  show outline.entry.where(level: 1): strong
  outline(title: [Contents], depth: 2, indent: 1.4em)
  pagebreak()
}
