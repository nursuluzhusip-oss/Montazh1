// node render.js <timing.json> <outdir> [frame,frame,...|cover]
const{chromium}=require('playwright'),fs=require('fs');(async()=>{const[, ,tj,out,list]=process.argv,T=JSON.parse(fs.readFileSync(tj)),b=await chromium.launch();fs.mkdirSync(out,{recursive:true});
const mk=async()=>{let p=await b.newPage({viewport:{width:1920,height:1080}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+__dirname+'/page.html');await p.evaluate(T_=>{T=T_;at(30);return document.fonts.ready},T);return p};
if(list=='cover'){let p=await mk();await p.evaluate(()=>frame('cover',1.6,.7,{cover:1,wt:99}));await p.screenshot({path:out+'/cover.png'});return b.close()}
const N=list?list.split(',').map(Number):[...Array(Math.round(T.total*30)).keys()];let q=0;
await Promise.all([1,2,3,4].map(async()=>{let p=await mk();while(q<N.length){let k=N[q++];await p.evaluate(k=>at(k),k);await p.screenshot({path:`${out}/${String(k).padStart(5,'0')}.jpg`,type:'jpeg',quality:92})}}));await b.close()})()
