#show: doc => article(
  title: [$title$],
  subtitle: [$subtitle$],
  course: [$course$],
  date: [$report-date$],
  note: [$cover-note$],
$if(team-with-ids)$
  team: grid(columns: (auto, auto, auto), column-gutter: 20pt, row-gutter: 10pt, align: left,
$for(team-with-ids)$    [*$it.name$*], [$it.id$], [$it.role$],
$endfor$  ),
$else$
  team: grid(columns: (auto, auto), column-gutter: 20pt, row-gutter: 10pt, align: left,
$for(team)$    [*$it.name$*], [$it.role$],
$endfor$  ),
$endif$
  doc,
)
