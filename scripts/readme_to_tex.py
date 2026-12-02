"""Converte datasets/README.md in datasets/README.tex (senza pandoc), con lo stesso contenuto.

Gestisce: titoli, paragrafi, elenchi puntati e numerati (anche annidati), tabelle, blocchi di codice,
citazioni, linee orizzontali, grassetto, corsivo, codice inline e link.

Uso:  python3 -I scripts/readme_to_tex.py
Poi:  cd datasets && xelatex -interaction=nonstopmode README.tex   (due passate, per indice e tabelle)
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "datasets"
SRC = ROOT / "README.md"
DST = ROOT / "README.tex"

SPECIAL = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
           "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}


def esc(s):
    return "".join(SPECIAL.get(c, c) for c in s)


def inline(s):
    """Markdown inline -> LaTeX. Il codice viene protetto prima dell'escape."""
    codes = []

    def keep_code(m):
        codes.append(m.group(1))
        return f"\x00{len(codes) - 1}\x00"

    s = re.sub(r"`([^`]+)`", keep_code, s)
    links = []

    def keep_link(m):
        links.append((m.group(1), m.group(2)))
        return f"\x01{len(links) - 1}\x01"

    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", keep_link, s)
    s = esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"\\emph{\1}", s)
    s = re.sub(r"\x00(\d+)\x00", lambda m: r"\texttt{" + esc(codes[int(m.group(1))]).replace("/", "/\\allowbreak{}") + "}", s)
    s = re.sub(r"\x01(\d+)\x01", lambda m: r"\href{" + links[int(m.group(1))][1].replace("#", r"\#")
               + "}{" + esc(links[int(m.group(1))][0]) + "}", s)
    return s


def table(rows):
    header = [c.strip() for c in rows[0].strip().strip("|").split("|")]
    body = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows[2:]]
    n = len(header)
    # larghezza colonne: proporzionale alla lunghezza media del contenuto, minimo 1.5 cm
    lens = [max(len(header[i]), *(len(r[i]) if i < len(r) else 0 for r in body), 4) for i in range(n)]
    total = sum(lens)
    avail = 0.95  # frazione della larghezza di pagina
    widths = [max(1.6, avail * l / total * 16) for l in lens]
    spec = "".join(f"p{{{w:.2f}cm}}" for w in widths)
    out = [r"\begin{longtable}{" + spec + "}", r"\hline"]
    out.append(" & ".join(r"\textbf{" + inline(h) + "}" for h in header) + r" \\ \hline")
    out.append(r"\endfirsthead")
    out.append(r"\hline " + " & ".join(r"\textbf{" + inline(h) + "}" for h in header) + r" \\ \hline \endhead")
    for r in body:
        cells = (r + [""] * n)[:n]
        out.append(" & ".join(inline(c) for c in cells) + r" \\ \hline")
    out.append(r"\end{longtable}")
    return "\n".join(out) + "\n"


def convert(md):
    lines = md.splitlines()
    out = []
    i = 0
    para = []
    list_stack = []  # (indent, tipo)

    def flush_para():
        nonlocal para
        if para:
            out.append(inline(" ".join(x.strip() for x in para)) + "\n")
            para = []

    def close_lists(to_indent=-1):
        while list_stack and list_stack[-1][0] > to_indent:
            _, tipo = list_stack.pop()
            out.append(r"\end{" + tipo + "}")

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if stripped.startswith("```"):
            flush_para(); close_lists()
            code = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            out.append(r"\begin{verbatim}" + "\n" + "\n".join(code) + "\n" + r"\end{verbatim}")
            i += 1
            continue
        if stripped.startswith("|"):
            flush_para(); close_lists()
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i])
                i += 1
            out.append(table(block))
            continue
        if re.fullmatch(r"-{3,}", stripped):
            flush_para(); close_lists()
            out.append(r"\medskip\hrule\medskip")
            i += 1
            continue
        m = re.match(r"(#{1,3})\s+(.*)", stripped)
        if m:
            flush_para(); close_lists()
            level = len(m.group(1))
            cmd = {1: "section", 2: "subsection", 3: "subsubsection"}[level]
            titolo = inline(m.group(2))
            # titoli non numerati, come nel Markdown; entrano comunque nell'indice
            out.append(f"\\{cmd}*{{{titolo}}}\\addcontentsline{{toc}}{{{cmd}}}{{{titolo}}}")
            i += 1
            continue
        if stripped.startswith(">"):
            flush_para(); close_lists()
            q = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q.append(lines[i].strip()[1:].strip())
                i += 1
            out.append(r"\begin{quote}" + inline(" ".join(q)) + r"\end{quote}")
            continue
        m = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)", line)
        if m:
            flush_para()
            indent = len(m.group(1))
            tipo = "enumerate" if m.group(2)[0].isdigit() else "itemize"
            while list_stack and list_stack[-1][0] > indent:
                close_lists(indent)
            if not list_stack or list_stack[-1][0] < indent:
                list_stack.append((indent, tipo))
                out.append(r"\begin{" + tipo + "}")
            elif list_stack[-1][1] != tipo:
                close_lists(indent - 1)
                list_stack.append((indent, tipo))
                out.append(r"\begin{" + tipo + "}")
            out.append(r"\item " + inline(m.group(3)))
            i += 1
            # righe di continuazione dell'elemento (indentate, non vuote)
            while i < len(lines) and lines[i].strip() and lines[i].startswith(" " * (indent + 2)) \
                    and not re.match(r"^\s*([-*]|\d+\.)\s+", lines[i]):
                out[-1] += " " + inline(lines[i].strip())
                i += 1
            continue
        if not stripped:
            flush_para(); close_lists()
            i += 1
            continue
        if list_stack:
            close_lists()
        para.append(line)
        i += 1
    flush_para(); close_lists()
    return "\n".join(out)


PREAMBOLO = r"""\documentclass[11pt,a4paper]{article}
\usepackage{fontspec}
\usepackage[italian]{babel}
\usepackage[a4paper,margin=2cm]{geometry}
\usepackage{longtable}
\usepackage{hyperref}
\usepackage{verbatim}
\usepackage{xcolor}
\hypersetup{colorlinks=true,urlcolor=blue!50!black,linkcolor=black}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.4em}
\setlength{\LTleft}{0pt}
\setlength{\LTright}{0pt}
\title{Dataset ferroviari (Italia): contenuto dettagliato}
\date{}
\begin{document}
\maketitle
\tableofcontents
\newpage
"""


def main():
    md = SRC.read_text(encoding="utf-8")
    # il titolo del documento è già nel preambolo: lo togliamo dal corpo per non duplicarlo
    md = re.sub(r"^# [^\n]*\n", "", md, count=1)
    body = convert(md)
    DST.write_text(PREAMBOLO + body + "\n\\end{document}\n", encoding="utf-8")
    print(f"Scritto {DST}")


if __name__ == "__main__":
    main()
