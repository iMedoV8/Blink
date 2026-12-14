#show: doc => article(
  title: [$title$],
  subtitle: [$subtitle$],
  course: [$course$],
  date: [$report-date$],
  note: [$cover-note$],
  team: grid(columns: (auto, auto, auto), column-gutter: 20pt, row-gutter: 10pt, align: left,
$for(team)$    [*$it.name$*], [$it.id$], [$it.role$],
$endfor$  ),
  doc,
)
