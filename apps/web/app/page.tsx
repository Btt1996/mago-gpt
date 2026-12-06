'use client';
import { useEffect, useRef, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeHighlight from 'rehype-highlight';

const API = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
type Msg = { role: string; content: string };
// serverId (AUD-005 fix): the API-side conversation id that carries the model's
// multi-turn context. Created lazily on first send, stored with the local
// record, and sent with every /api/chat/stream request for this conversation.
type Conv = { id: string; title: string; serverId?: string; messages: Msg[] };
const isArabic = (t: string) => /[\u0600-\u06FF]/.test(t);

export default function Page() {
  const [convs, setConvs] = useState<Conv[]>([]);
  const [active, setActive] = useState<string>('');
  const [input, setInput] = useState('');
  const [lang, setLang] = useState('auto');
  const [busy, setBusy] = useState(false);
  const [provider, setProvider] = useState('');
  const [err, setErr] = useState('');
  const [note, setNote] = useState('');
  const endRef = useRef<HTMLDivElement>(null);
  const serverIds = useRef<Record<string, string>>({});

  useEffect(() => { try { const s = JSON.parse(localStorage.getItem('mago-convs') || '[]'); setConvs(s); if (s[0]) setActive(s[0].id); for (const c of s) if (c.serverId) serverIds.current[c.id] = c.serverId; } catch {} }, []);
  // Audit fix (MAGO-AUD-008): the header previously hardcoded "Demo provider"
  // even when the API was serving a live model. Show the real provider.
  useEffect(() => { fetch(`${API}/health`).then(r => r.json()).then(j => setProvider(j.provider || '')).catch(() => setProvider('')); }, []);
  useEffect(() => { localStorage.setItem('mago-convs', JSON.stringify(convs)); endRef.current?.scrollIntoView({ behavior: 'smooth' }); }, [convs]);
  const conv = convs.find(c => c.id === active);

  function newConv() { const c: Conv = { id: Date.now().toString(), title: 'New conversation', messages: [] as Msg[] }; setConvs([c, ...convs]); setActive(c.id); setErr(''); setNote(''); }
  function update(id: string, messages: Msg[]) { setConvs(cs => cs.map(c => c.id === id ? { ...c, messages, title: c.messages.length ? c.title : (messages[0]?.content.slice(0, 32) || c.title) } : c)); }

  // AUD-005 fix: obtain (once) and remember the server-side conversation id for
  // a local conversation. Throws on failure — the caller surfaces the error and
  // aborts the send rather than silently falling back to context-free mode.
  async function ensureServerId(c: Conv): Promise<string> {
    const known = c.serverId || serverIds.current[c.id];
    if (known) return known;
    const r = await fetch(`${API}/api/conversations`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ title: c.title }) });
    if (!r.ok) throw new Error(`API ${r.status} — could not create a server conversation. Is the backend running on ${API}?`);
    const sid = (await r.json()).id as string;
    serverIds.current[c.id] = sid;
    setConvs(cs => cs.map(x => x.id === c.id ? { ...x, serverId: sid } : x));
    return sid;
  }
  function forgetServerId(c: Conv) { delete serverIds.current[c.id]; setConvs(cs => cs.map(x => x.id === c.id ? { ...x, serverId: undefined } : x)); }

  async function send(regen = false) {
    // AUD-026: previously, with no conversation selected (fresh start), Send
    // silently did nothing. Create the local conversation synchronously.
    let target = convs.find(c => c.id === active) || conv;
    if (!target) { target = { id: Date.now().toString(), title: 'New conversation', messages: [] as Msg[] }; setConvs(cs => [target as Conv, ...cs]); setActive(target.id); }
    let msgs = [...target.messages];
    let text = input.trim();
    if (regen) { const lastUser = [...msgs].reverse().find(m => m.role === 'user'); if (!lastUser) return; text = lastUser.content; msgs = msgs.slice(0, msgs.lastIndexOf(lastUser)); }
    if (!text) return;
    setBusy(true); setErr(''); setNote('');
    // Resolve the server conversation BEFORE touching local state: if the API
    // is unreachable we abort with the error visible and the input intact.
    let sid: string;
    const hadServerId = !!(target.serverId || serverIds.current[target.id]);
    try { sid = await ensureServerId(target); }
    catch (e: any) { setErr(e.message || 'Could not reach the API'); setBusy(false); return; }
    if (regen && hadServerId) {
      // Drop the last exchange server-side too, so the re-send is a genuine
      // regeneration and not a duplicated pair in the model's context.
      try {
        const rw = await fetch(`${API}/api/conversations/${sid}/rewind`, { method: 'POST' });
        if (rw.status === 404) { // API forgot this conversation (in-memory store, restarted)
          forgetServerId(target);
          sid = await ensureServerId({ ...target, serverId: undefined });
          setNote('The API no longer has this conversation (its history is kept in memory and is lost on restart). A fresh server conversation was started — the model no longer sees the earlier messages.');
        } else if (!rw.ok) throw new Error(`API ${rw.status} — could not rewind the server conversation`);
      } catch (e: any) { setErr(e.message || 'Regenerate failed'); setBusy(false); return; }
    }
    setInput('');
    msgs = [...msgs, { role: 'user', content: text }, { role: 'assistant', content: '' }];
    update(target.id, msgs);
    try {
      const doFetch = (id: string) => fetch(`${API}/api/chat/stream`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ message: text, language: lang, conversation_id: id }) });
      let r = await doFetch(sid);
      if (r.status === 404) {
        // Server-id loss (API restarted since this page/conversation began):
        // recreate ONCE and tell the user context was lost — never silently
        // continue in context-free mode.
        forgetServerId(target);
        sid = await ensureServerId({ ...target, serverId: undefined });
        setNote('The API no longer has this conversation (its history is kept in memory and is lost on restart). A fresh server conversation was started — the model no longer sees the earlier messages.');
        r = await doFetch(sid);
      }
      if (!r.ok || !r.body) throw new Error(`API ${r.status} — is the backend running on ${API}?`);
      const reader = r.body.getReader(); const dec = new TextDecoder(); let acc = ''; let buf = '';
      // Audit fix (MAGO-AUD-009): decode with stream:true and keep the partial
      // line tail in `buf` — previously a frame split across TCP chunks (or a
      // multi-byte Arabic char split across chunks) was silently dropped.
      for (;;) { const { done, value } = await reader.read(); if (done) break;
        buf += dec.decode(value, { stream: true });
        const lines = buf.split('\n'); buf = lines.pop() || '';
        for (const line of lines) { if (!line.startsWith('data: ')) continue; let j: any = null; try { j = JSON.parse(line.slice(6)); } catch { continue; } if (j.token) { acc += j.token; update(target.id, [...msgs.slice(0, -1), { role: 'assistant', content: acc }]); } if (j.error) throw new Error(j.error); } }
      if (!acc) throw new Error('Empty response from API');
    } catch (e: any) { setErr(e.message || 'Request failed'); update(target.id, msgs.slice(0, -1)); }
    setBusy(false);
  }

  return (
    <div className="flex h-screen">
      <aside className="hidden md:flex w-64 flex-col bg-panel border-r border-[#2c2145] p-3 gap-2">
        <div className="text-xl font-bold"><span className="text-gold">MAGO</span> <span className="text-tyrian" style={{color:'#a678e8'}}>GPT</span></div>
        <div className="text-xs opacity-70">Intelligence born in Carthage 🇹🇳</div>
        <button onClick={newConv} className="mt-3 rounded bg-tyrian px-3 py-2 text-sm text-white">+ New conversation</button>
        <div className="overflow-auto flex-1">{convs.map(c => (<button key={c.id} onClick={() => setActive(c.id)} className="block w-full text-left truncate rounded px-2 py-2 text-sm hover:bg-[#221839]">{c.title}</button>))}</div>
      </aside>
      <main className="flex-1 flex flex-col">
        <header className="flex items-center gap-3 border-b border-[#2c2145] p-3">
          <span className="md:hidden font-bold text-gold">MAGO GPT</span>
          <select value={lang} onChange={e => setLang(e.target.value)} className="bg-panel rounded px-2 py-1 text-sm border border-[#2c2145]">
            <option value="auto">Auto</option><option value="derja">Derja</option><option value="arabic">العربية</option><option value="french">Français</option><option value="english">English</option>
          </select>
          <span className="text-xs opacity-60">{provider ? `Provider: ${provider}${provider === 'demo' ? ' — connect a model key in the API for live answers' : ''}` : 'Provider: …'}</span>
        </header>
        <div className="flex-1 overflow-auto p-4 space-y-4 max-w-3xl w-full mx-auto">
          {!conv || conv.messages.length === 0 ? (<div className="text-center mt-16"><div className="text-3xl font-bold text-gold">Ahla bik 👋</div><p className="opacity-70 mt-2">Ask in Derja, Arabic, French or English — code-switching welcome.</p></div>) : null}
          {conv?.messages.map((m, i) => (
            <div key={i} dir={isArabic(m.content) ? 'rtl' : 'ltr'} className={m.role === 'user' ? 'text-right' : ''}>
              <div className={`inline-block rounded-2xl px-4 py-3 max-w-[90%] text-left ${m.role === 'user' ? 'bg-tyrian text-white' : 'bg-panel'}`} dir={isArabic(m.content) ? 'rtl' : 'ltr'}>
                {m.role === 'assistant' ? (<div className="prose prose-invert max-w-none"><ReactMarkdown remarkPlugins={[remarkGfm]} rehypePlugins={[rehypeHighlight]}>{m.content || '…'}</ReactMarkdown></div>) : m.content}
                {m.role === 'assistant' && m.content ? (<div className="mt-2 flex gap-2 text-xs opacity-70"><button onClick={() => navigator.clipboard.writeText(m.content)}>Copy</button>{i === conv.messages.length - 1 && <button onClick={() => send(true)}>Regenerate</button>}</div>) : null}
              </div>
            </div>))}
          {busy && <div className="text-sm opacity-60">MAGO is thinking…</div>}
          {note && <div className="rounded bg-amber-900/40 border border-amber-700 px-3 py-2 text-sm">{note}</div>}
          {err && <div className="rounded bg-red-900/40 border border-red-700 px-3 py-2 text-sm">{err}</div>}
          <div ref={endRef} />
        </div>
        <div className="p-3 border-t border-[#2c2145]"><div className="max-w-3xl mx-auto flex gap-2">
          <input value={input} onChange={e => setInput(e.target.value)} onKeyDown={e => e.key === 'Enter' && send()} placeholder="Ahla… اكتب بالدارجة، العربية، français ou English" className="flex-1 rounded-xl bg-panel border border-[#2c2145] px-4 py-3 outline-none" />
          <button onClick={() => send()} disabled={busy} className="rounded-xl bg-gold text-black font-semibold px-5 disabled:opacity-50">Send</button>
        </div></div>
      </main>
    </div>
  );
}
