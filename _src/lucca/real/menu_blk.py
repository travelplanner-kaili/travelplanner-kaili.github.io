# The fold-out menu block in a place's card (s.menu / menuNote / menuTitle), shared by city builds (2026-11-28, Rome; Venice has its own copy).
def apply(out):
    _m = "${s.remind ? `<div><dt>小提醒</dt><dd>${list(s.remind)}</dd></div>` : \"\"}"
    if out.count(_m) != 1: _m = '${remind.length ? `<div><dt>小提醒</dt><dd><ul>${remind.map(t => `<li>${esc(t)}</li>`).join("")}</ul></dd></div>` : ""}'   # Lucca's card
    assert out.count(_m) == 1, out.count(_m)
    out = out.replace(_m, _m + "\n      ${s.menu ? `<div class=\"menu-blk\"><dt>${esc((s.menuTitle || [\"菜單（中英對照）\"])[0])} <span class=\"t-menuic\" title=\"有翻譯菜單\"><svg viewBox='0 0 24 24' width='1em' height='1em' aria-hidden='true' fill='none' stroke='currentColor' stroke-width='2.2' stroke-linejoin='round' stroke-linecap='round'><path d='M6 2.5h8l4.5 4.5v14.5H6z'/><path d='M14 2.5V7h4.5'/><path d='M9 12h6.5M9 15.5h6.5M9 19h4'/></svg></span></dt><dd><details><summary>${esc((s.menuTitle || [0, \"展開菜單\"])[1])}</summary>${s.menu.map(([h, rows]) => `<h4>${esc(h)}</h4><ul class=\"menu-list\">${rows.map(([it, en, zh, p]) => `<li>${p ? `<span class=\"mi-p\">€${esc(p)}</span>` : \"\"}<b>${esc(it)}</b>${en ? `<br><span class=\"mi-en\">${esc(en)}</span>` : \"\"}<br>${esc(zh)}</li>`).join(\"\")}</ul>`).join(\"\")}${s.menuNote ? `<ul>${s.menuNote.map(t => `<li>${esc(t)}</li>`).join(\"\")}</ul>` : \"\"}</details></dd></div>` : \"\"}", 1)
    _c = 'closest("a, button, input, select, textarea, summary, [role=button]")'
    if out.count(_c) == 1:
        out = out.replace(_c, 'closest("a, button, input, select, textarea, summary, [role=button], .menu-blk")', 1)
    out = out.replace('</head>', '<style>.menu-blk details summary { cursor: pointer; font-weight: 700; color: var(--route, #B5541C); } .menu-blk h4 { margin: 12px 0 4px; } .menu-list { list-style: none; padding: 0; margin: 0; } .menu-list li { padding: 5px 0; border-bottom: 1px dashed var(--line); line-height: 1.45; } .menu-list .mi-p { float: right; font-weight: 700; margin-left: 8px; } .menu-list .mi-en { font-size: .88em; color: var(--muted); font-style: italic; }</style>\n</head>', 1)
    return out
