const{chromium}=require('playwright');(async()=>{let b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+__dirname+'/page.html');
for(let i=0;i<5;i++){await p.evaluate(i=>{frame(i,1.6,.6);return document.fonts.ready},i);await p.screenshot({path:process.argv[2]+'/f'+i+'.png'})}await b.close()})()
