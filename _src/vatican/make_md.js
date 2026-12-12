// 2026-12-12 她要：梵蒂岡導覽也有一份像 rome_art.md 的純文字檔，給 ChatGPT 等 AI 讀。
// build.py 每次都會跑這支：用 Playwright 打開剛建好的 vatican/index.html，直接讀頁面裡的資料（ZONES、ROOMS、HLX、HLQA、TIER…），
// 寫成 vatican/vatican_guide.md。內容不用另外維護，導覽改了它就跟著改。
// 用法：NODE_PATH=/opt/node-tools/node_modules node _src/vatican/make_md.js <repo>
const {chromium}=require('playwright'), fs=require('fs'), path=require('path');
(async()=>{
  const repo=process.argv[2]; const b=await chromium.launch(); const p=await b.newPage();
  await p.route(/^https?:/,r=>r.abort());   // 不連網，圖片之類的都不載
  await p.goto('file://'+path.join(repo,'vatican','index.html')); await p.waitForTimeout(300);
  const md=await p.evaluate(()=>{
    const T=s=>String(s||"").replace(/\[\[(\w+)\]\]/g,"$1 號").replace(/\s+/g," ").trim();
    const li=L=>(L||[]).map(x=>Array.isArray(x)?`- **${T(x[0])}**：${T(x[1])}`:`- ${T(x)}`).join("\n");
    const html2md=h=>{ if(!h) return ""; const d=document.createElement("div"); d.innerHTML=h; let out=[];
      d.querySelectorAll("table").forEach(t=>{ const rows=[...t.rows].map(r=>[...r.cells].map(c=>T(c.textContent).replace(/\|/g,"／")));
        if(!rows.length) return; out.push("| "+rows[0].join(" | ")+" |","|"+rows[0].map(()=>"---").join("|")+"|",...rows.slice(1).map(r=>"| "+r.join(" | ")+" |")); });
      return out.join("\n"); };
    const qa=(L,lv)=>(L||[]).map(x=>`${lv} ${T(x.q)}\n\n**簡答**：${T(x.a)}\n${x.list&&x.list.length?"\n"+li(x.list)+"\n":""}${x.html?"\n"+html2md(x.html)+"\n":""}`).join("\n");
    const NAME={}; ZONES.forEach(z=>{ if(z.id) NAME[z.id]=z; });
    const no=id=>stopNo(id);
    let o=[];
    o.push("# 梵蒂岡博物館 館內導覽（文字版）","",
      "> 這份檔案由導覽網頁 https://travelplanner-kaili.github.io/vatican/ 自動產生，網頁更新時會跟著更新。",
      "> 展廳編號照網站的參觀順序：數字是主路線，2a、2b、3a、12a 是支線（岔出去看完再走回來）。","",
      `最新更新：${window.MAP_UPDATED||""}（台北時間）`,"");
    // 分級說明
    o.push("## 展廳分級","");
    for(const k of [1,2,3]) o.push(`- **${TIERN[k]}**：${T(TIERD[k])}`);
    o.push("");
    // 路線
    o.push("## 參觀路線","","### 官方路線（完整參觀順序）","");
    ZONES.forEach(z=>{ if(z.seg){ o.push("",`**${T(z.seg)}**`,""); return; }
      o.push(`- **${no(z.id)}** ${z.zh}（${z.it}）${z.br?"〔支線〕":""}${TIER[z.id]?"・"+TIERN[TIER[z.id][0]].split("・")[0]:""}${z.sub?"：":""}${T(z.sub)}`); });
    o.push("","### ⚡ 捷徑（一早直衝拉斐爾畫室和西斯汀）","");
    SHORT.forEach(([n,id,t,d])=>o.push(`${n}. ${id?no(id)+" 號 ":""}${T(t)}${d?"：":""}${T(d)}`));
    o.push("");
    // 各展廳
    o.push("## 各展廳","");
    ZONES.filter(z=>z.id).forEach(z=>{ const id=z.id, r=ROOMS[id]||{}, x=HLX[id], t=TIER[id];
      o.push(`---`,"",`## ${no(id)}. ${z.zh}（${z.it}）`,"");
      if(z.br) o.push("支線：岔出去看完再走回正路。","");
      if(r.intro) o.push(`> ${T(r.intro)}`,"");
      if(r.alert){ const d=document.createElement("div"); d.innerHTML=r.alert; d.querySelectorAll("svg").forEach(x=>x.remove()); d.querySelectorAll(".qn").forEach(q=>q.textContent=` ${q.textContent} 號`); d.querySelectorAll("h3,h4").forEach(h=>h.textContent="\n**"+h.textContent.trim()+"**\n"); d.querySelectorAll("li").forEach(l=>l.prepend("\n- ")); o.push(d.textContent.replace(/[ \t]+/g," ").replace(/\n\s*\n+/g,"\n\n").trim(),""); }
      if(r.facts) o.push(r.facts.map(T).join("・"),"");
      // 參觀建議
      o.push(`### 參觀建議`,"");
      if(x){ o.push("#### 這是什麼","",T(x.what.lead),""); if(x.what.pts) o.push(li(x.what.pts),""); }
      if(t){ o.push(`#### 分級：${TIERN[t[0]]}`,"",T(t[1]),""); if(TIERW[id]) o.push(`**分級的取捨**：${T(TIERW[id])}`,""); }
      const v=x&&x.view||VIEWW[id];
      if(v){ o.push(`#### 怎麼看：${T(v.h)}`,""); if(v.lead) o.push(T(v.lead),""); if(v.pts) o.push(li(v.pts),""); }
      if((x&&x.cards&&r.hl)||HLQA[id]){ o.push("#### 怎麼逛","");
        if(x&&x.cards&&r.hl){ if(r.hlIntro) o.push(T(r.hlIntro),""); r.hl.forEach((c,i)=>{ o.push(`**${i+1}. ${T(c.t)}**${c.it?"（"+c.it+"）":""}${c.star?"・第 "+c.star+" 必看":""}${c.w?"　📍 "+T(c.w):""}`,"",li(c.pts),""); }); }
        if(HLQA[id]) o.push(qa(HLQA[id],"#####"),""); }
      // 背景知識
      if(r.bg&&r.bg.qa&&r.bg.qa.length){ o.push("### 背景知識",""); o.push(qa(r.bg.qa,"####"),""); }
      // 作品解析
      if(r.groups&&r.groups.length){ o.push("### 作品解析","");
        const t3=t&&t[0]===3; let k=0;
        r.groups.forEach(g=>{ o.push(`#### ${T(g.name)}${t3&&!/選看/.test(g.name)?"（選看）":""}`,""); if(g.note) o.push(T(g.note),"");
          g.items.forEach(it=>{ const n=it.n||String(++k);
            o.push(`- **${n}. ${T(it.t)}**${it.it?"（"+T(it.it)+"）":""}${it.must&&!t3?"【必看】":""}${it.w?"　📍 "+T(it.w):""}${it.y?"："+T(it.y):""}`);
            if(it.pos){ o.push(`  - 藝術史定位：${T(it.pos)}`); (it.pts||[]).forEach(q=>o.push(`  - ${T(q[0])}：${T(q[1])}`)); } });
          o.push(""); }); }
      if(r.tips){ o.push("### 實用資訊",""); if(r.tips.warn) o.push(li(r.tips.warn)); if(r.tips.list) o.push(li(r.tips.list)); o.push(""); }
    });
    return o.join("\n").replace(/\n{3,}/g,"\n\n");
  });
  fs.writeFileSync(path.join(repo,'vatican','vatican_guide.md'),md);
  console.log('vatican/vatican_guide.md written ('+md.length+' chars)');
  await b.close();
})();
