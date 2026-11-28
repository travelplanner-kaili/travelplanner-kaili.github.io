# The fold-out menu block in a place's card (s.menu / menuNote / menuTitle), shared by city builds (2026-11-28, Rome; Venice has its own copy).
def apply(out):
    _m = "${s.remind ? `<div><dt>小提醒</dt><dd>${list(s.remind)}</dd></div>` : \"\"}"
    assert out.count(_m) == 1, out.count(_m)
    out = out.replace(_m, _m + "\n      ${s.menu ? `<div class=\"menu-blk\"><dt>${esc((s.menuTitle || [\"菜單（中英對照）\"])[0])} <span class=\"t-menuic\" title=\"有翻譯菜單\"><svg viewBox='0 0 24 24' width='1em' height='1em' aria-hidden='true'><path d='M5 2v8a3 3 0 0 0 2.5 3V22h3v-9A3 3 0 0 0 13 10V2h-2v7h-1V2H8v7H7V2zM19.5 2C17 2 15 5 15 9v5h2v8h2.5z' fill='currentColor'/></svg></span></dt><dd><details><summary>${esc((s.menuTitle || [0, \"展開菜單\"])[1])}</summary>${s.menu.map(([h, rows]) => `<h4>${esc(h)}</h4><ul class=\"menu-list\">${rows.map(([it, en, zh, p]) => `<li>${p ? `<span class=\"mi-p\">€${esc(p)}</span>` : \"\"}<b>${esc(it)}</b>${en ? `<br><span class=\"mi-en\">${esc(en)}</span>` : \"\"}<br>${esc(zh)}</li>`).join(\"\")}</ul>`).join(\"\")}${s.menuNote ? list(s.menuNote) : \"\"}</details></dd></div>` : \"\"}", 1)
    _c = 'closest("a, button, input, select, textarea, summary, [role=button]")'
    if out.count(_c) == 1:
        out = out.replace(_c, 'closest("a, button, input, select, textarea, summary, [role=button], .menu-blk")', 1)
    out = out.replace('</head>', '<style>.menu-blk details summary { cursor: pointer; font-weight: 700; color: var(--route, #B5541C); } .menu-blk h4 { margin: 12px 0 4px; } .menu-list { list-style: none; padding: 0; margin: 0; } .menu-list li { padding: 5px 0; border-bottom: 1px dashed var(--line); line-height: 1.45; } .menu-list .mi-p { float: right; font-weight: 700; margin-left: 8px; } .menu-list .mi-en { font-size: .88em; color: var(--muted); font-style: italic; }</style>\n</head>', 1)
    return out
