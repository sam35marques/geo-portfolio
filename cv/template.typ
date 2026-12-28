// Modelo do CV público (Typst, já incluído no Quarto). Textos em cv_en.typ e cv_pt.typ.
// Gerar da raiz do repositório:
//   quarto typst compile cv/cv_en.typ site/cv/samuel-marques-cv-en.pdf
//   quarto typst compile cv/cv_pt.typ site/cv/samuel-marques-cv-pt.pdf
// Versão pública: sem telefone, sem e-mail e sem datas nos empregos (decisão do autor).
#let ink = rgb("#1E2140")
#let ink2 = rgb("#5B607A")
#let blue = rgb("#0072B2")

#let cv(lang: "en", title: "", name: "", role: "", contact: (), body) = {
  set document(title: title, author: name)
  set page(paper: "a4", margin: (x: 1.9cm, y: 1.6cm), footer: context align(right, text(8pt, fill: ink2)[#name · #counter(page).display()]))
  set text(font: "Segoe UI", size: 10.2pt, fill: ink, lang: lang)
  set par(leading: 0.68em, spacing: 0.75em)
  set list(marker: text(fill: ink2)[•], indent: 0pt, body-indent: 0.6em, spacing: 0.75em)
  show link: set text(fill: blue)
  show heading.where(level: 1): it => block(above: 1.25em, below: 0.7em, sticky: true)[
    #text(11.5pt, weight: "semibold", fill: ink, it.body)
    #v(-0.55em)
    #line(length: 100%, stroke: 0.6pt + rgb("#C9CDDC"))
  ]
  show heading.where(level: 2): it => block(above: 0.95em, below: 0.55em, sticky: true, text(9.8pt, weight: "semibold", it.body))
  text(20pt, weight: "semibold", name)
  v(-0.6em)
  text(10.5pt, fill: ink2, role)
  v(-0.3em)
  text(9pt, contact.join([ · ]))
  body
}
