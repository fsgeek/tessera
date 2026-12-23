-- Inline code: a run of more than 24 characters without a space may break after any character, with no hyphen added.
local esc = {['\\']='\\textbackslash{}',['{']='\\{',['}']='\\}',['$']='\\$',['&']='\\&',['#']='\\#',['%']='\\%',['_']='\\_',
  ['^']='\\textasciicircum{}',['~']='\\textasciitilde{}',['`']='\\textasciigrave{}',["'"]='\\textquotesingle{}',['"']='\\textquotedbl{}',
  ['-']='-{}',['<']='<{}',['>']='>{}'}
function Code(el)
  if not el.text:find('[^ ]' .. ('[^ ]'):rep(24)) then return nil end
  local out = {}
  for word in (el.text .. ' '):gmatch('([^ ]*) ') do
    local w = {}
    for _, c in utf8.codes(word) do local ch = utf8.char(c); w[#w + 1] = esc[ch] or ch end
    out[#out + 1] = table.concat(w, #word > 24 and '\\allowbreak{}' or '')
  end
  return pandoc.RawInline('latex', '\\texttt{' .. table.concat(out, '\\ ') .. '}')
end
