// node shoot.js <in.dc.html> <out.png> : アートボードを 2 倍で撮る。書体は fontsource のローカル版を差す
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const [src,png]=process.argv.slice(2),F=process.env.LT_FONTS||path.resolve(__dirname,'../fonts');
const dc=fs.readFileSync(src,'utf8').match(/<x-dc>([\s\S]*)<\/x-dc>/)[1].replace(/<link[^>]*>/g,'').replace(/<\/?helmet>/g,'').replace(/\/_blob\/[0-9a-f]+/g,'file://'+(process.env.LT_LOGO||path.resolve(__dirname,'logo-light.svg')));
let css='';for(const [d,ws] of [['x_fontsource-zen-kaku-gothic-new-6.0.1',[400,500,700]],['x_fontsource-ibm-plex-mono-6.0.2',[400,500,600]]])for(const w of ws)css+=fs.readFileSync(`${F}/${d}/package/${w}.css`,'utf8').replace(/url\(\.\//g,`url(file://${F}/${d}/package/`);
const t=png.replace(/\.png$/,'.html');fs.writeFileSync(t,`<!doctype html><html lang="ja"><head><meta charset="utf-8"><style>${css}</style></head><body>${dc}</body></html>`);
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1280,height:800},deviceScaleFactor:2});await p.goto('file://'+path.resolve(t));await p.evaluate(()=>document.fonts.ready);
const r=await p.evaluate(()=>{const e=document.querySelector('body>div'),R=e.getBoundingClientRect(),o=[];e.querySelectorAll('div,h1').forEach(x=>{const q=x.getBoundingClientRect();if(q.right>R.right-60||x.scrollWidth>x.clientWidth+1)o.push(x.textContent.slice(0,24)+' '+x.scrollWidth+'/'+x.clientWidth)});return{w:R.width,h:R.height,o}});
console.log(r);await p.setViewportSize({width:r.w,height:r.h});await p.screenshot({path:png});await b.close()})();
