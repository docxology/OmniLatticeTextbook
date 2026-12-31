# LaTeX Preamble

<!-- This block is injected into the LaTeX/PDF render before the body. It is
intentionally conservative and xelatex-safe: it does NOT use
`\DeclareUnicodeCharacter` (which breaks under xelatex). Page geometry,
fonts, and link colours are normally driven from `config.yaml` (layout /
typography); the packages below provide the features the chapter contract
relies on — booktabs/longtable tables, pandoc-crossref numbering, math,
code listings, and graphics. Adjust margins or line spacing here only if you
are not already setting them in config.yaml. -->

```latex
% --- Page geometry: conservative, print-friendly margins ---
\usepackage[letterpaper,margin=1in]{geometry}

% --- Tables (pandoc + pandoc-crossref emit booktabs/longtable) ---
\usepackage{booktabs}
\usepackage{longtable}
% Allow literal cross-reference labels to wrap without changing their text.
\ExplSyntaxOn
\cs_new_protected:Npn \booktablecode #1
  {
    \tl_if_in:nnTF {#1} {@}
      {\breaktt{#1}}
      {\booktexttt{#1}}
  }
\ExplSyntaxOff
\AddToHook{env/longtable/begin}{%
  \ifdefined\breaktt
    \let\booktexttt\texttt
    \let\texttt\booktablecode
  \fi
}
\usepackage{array}
\usepackage{multirow}

% --- Mathematics ---
\usepackage{amsmath}
\usepackage{amssymb}
\usepackage{mathtools}
\usepackage{amsthm}            % theorem/lemma/definition/proof environments
\IfFileExists{siunitx.sty}{\usepackage{siunitx}}{}          % \SI{}{} and \num{} dimensioned quantities (conditional: skip if siunitx.sty absent)
% Theorem-like environments (optional; chapters may also use portable block quotes).
\theoremstyle{plain}
\newtheorem{theorem}{Theorem}
\newtheorem{lemma}{Lemma}
\theoremstyle{definition}
\newtheorem{definition}{Definition}

% --- Graphics / figures ---
\usepackage{graphicx}
\usepackage{float}

% --- Captions (figures, tables) ---
\usepackage{caption}
\captionsetup{font=small,labelfont=bf,labelsep=period}

% --- Code blocks (verbatim / listings fallback) ---
\usepackage{fancyvrb}
% Use the book's configured monospace font for Unicode in code comments.
\ifdefined\setmonofont
  \setmonofont[Scale=MatchLowercase]{DejaVu Sans Mono}
\fi
\usepackage{upquote}

% --- Hyperlinks + cross-references (pandoc-crossref resolves the labels) ---
\usepackage{hyperref}
\hypersetup{
  colorlinks=true,
  linkcolor={[HTML]{B22222}},
  citecolor={[HTML]{B22222}},
  urlcolor={[HTML]{B22222}},
  breaklinks=true
}
\usepackage[capitalise,nameinlink]{cleveref}

% --- Running heads / footers ---
\usepackage{fancyhdr}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\small\nouppercase{\leftmark}}
\fancyhead[R]{\thepage}
\renewcommand{\headrulewidth}{0.4pt}

% Reserve space for three-digit section numbers in the article contents.
\makeatletter
\patchcmd{\l@section}{1.5em}{2.5em}{}{}
\renewcommand*\l@subsection{\@dottedtocline{2}{2.5em}{3.6em}}
\renewcommand*\l@subsubsection{\@dottedtocline{3}{6.1em}{4.6em}}
\makeatother

% --- Line spacing (modest; keep in sync with config.yaml layout.line_height) ---
\setstretch{1.15}

% --- Avoid overfull lines from long URLs / inline code ---
\sloppy
```
