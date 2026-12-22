// Node 22+. Video-only, trusted local pages, integer frame clock.
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
const check = (ok,msg) => {if (!ok) throw Error(msg)};
const load = p => JSON.parse(fs.readFileSync(p,'utf8').replace(/^\uFEFF/,''));
const version='0.2.9';
const root=process.env.VIDEO_AI_SEEK_HOME || path.join(process.env.LOCALAPPDATA || '', 'video-ai','seek2mp4',version);
const pkg=path.resolve(root,'node_modules/seek2mp4'), cli=path.join(pkg,'dist/cli.js');
function run(bin,args,cwd,timeout=120000) {
  const r=spawnSync(bin,args,{cwd,encoding:'utf8',windowsHide:true,timeout,maxBuffer:64*1024*1024});
  if(r.error)throw r.error;
  check(r.status===0,bin+' failed\n'+r.stderr.slice(-2000)+'\n'+r.stdout.slice(-1000));
  return r.stdout;
}
function render(){
  const [manifest,out,flag]=process.argv.slice(2);
  check(manifest && out && (!flag || flag==='--plan'),'node seek2mp4.mjs manifest.json video.mp4 [--plan]');
  const cfg=load(manifest);
  const {entry,width,height,fps=24,frames,detailRanges=[],workers=3,encoder='qsv'}=cfg;
  for(const key of Object.keys(cfg))check(['entry','width','height','fps','frames','detailRanges','workers','encoder'].includes(key),'Unknown option '+key);
  check([width,height,fps,frames,workers].every(v=>Number.isSafeInteger(v)&&v>0)&&width%2===0&&height%2===0&&fps<=120,'Invalid dimensions, fps, frames or workers');
  check(['qsv','nvenc','amf'].includes(encoder),'Hardware encoder required');
  check(Array.isArray(detailRanges),'Expected detailRanges');
  const shots=[];
  let cursor=0;
  function add(end,qp){
    if (end===cursor)return;
    if (shots.at(-1)?.qp===qp)shots.at(-1).end=end;
    else shots.push({start:cursor,end,qp});
    cursor=end;
  }
  for(const range of detailRanges){
    check(Array.isArray(range)&&range.length===2&&range.every(Number.isSafeInteger),'Expected [first,endExclusive]');
    const [a,b]=range;
    check(a>=cursor && a<b && b<=frames,'Unsorted, overlapping or invalid range '+range);
    add(a,14);add(b,10);
  }
  add(frames,14);
  const page=path.resolve(path.dirname(manifest),entry);
  check(!/^[a-z]+:\/\//i.test(entry)&&!/^[/\\]{2}/.test(page)&&/\.html?$/i.test(page),'Trusted local HTML required');
  const html=fs.readFileSync(page,'utf8');
  check(html.includes('window.seek') && (shots.length===1||html.includes('videoAiStartFrame')),'Install the window.seek adapter (references/seek2mp4.md)');
  console.table(shots);
  if(flag==='--plan')return;
  check(load(path.join(pkg,'package.json')).version===version,'Expected seek2mp4 '+version);
  const dst=path.resolve(out), receipt=dst+'.json';
  check(/\.mp4$/i.test(dst)&&!fs.existsSync(dst)&&!fs.existsSync(receipt),'Choose a new .mp4 path');
  fs.mkdirSync(path.dirname(dst),{recursive:true});
  const work=fs.mkdtempSync(path.join(path.dirname(dst),'.seek-'));
  const sha=p=>createHash('sha256').update(fs.readFileSync(p)).digest('hex');
  const plan={version,manifest:sha(manifest),html:sha(page),width,height,fps,frames,encoder,workers,shots};
  function probe(file,count){
    const data=JSON.parse(run('ffprobe',['-v','error','-show_streams','-of','json',file],work));
    const s=data.streams[0];
    check(data.streams.length===1 && s.codec_name==='h264' && s.width===width && s.height===height && +s.nb_frames===count && s.avg_frame_rate===fps+'/1' && Math.abs(+s.duration-count/fps)<.0001,'Unexpected stream '+file);
    return [s.profile,s.level,s.pix_fmt,s.color_range,s.color_space,s.time_base].join('/');
  }
  try {
    let sig;
    const files=[];
    for(const [i,shot] of shots.entries()){
      const file='part'+i+'.mp4', n=shot.end-shot.start;
      const log=run(process.execPath,[cli,'render',page,'-o',file,'--width',String(width),'--height',String(height),
        '--fps',String(fps),'--duration',String(n/fps),'--query','videoAiStartFrame='+shot.start+'&videoAiFps='+fps,
        '--workers',String(Math.min(workers,n)),'--encoder',encoder,'--qp',String(shot.qp),'--subframes','1','--stats'],work,Math.max(180000,n*5000));
      fs.writeFileSync(path.join(work,file+'.log'),log);
      const summary=log.split(/\r?\n/).find(s=>s.startsWith('Rendered '))||'';
      check(summary.startsWith('Rendered '+n+' frames ') && summary.includes(', '+encoder) && !summary.includes('x264'),'Unexpected encoder/count '+summary);
      shot.summary=summary;shot.gpu=log.split(/\r?\n/).find(s=>s.startsWith('GPU:'));
      console.log('QP',shot.qp,summary,shot.gpu||'');
      const format=probe(file,n);
      sig??=format;check(sig===format,'Incompatible segments');
      files.push("file '"+file+"'\nduration "+(n/fps).toFixed(9));
    }
    fs.writeFileSync(path.join(work,'list.txt'),files.join('\n')+'\n');
    run('ffmpeg',['-v','error','-xerror','-f','concat','-safe','1','-i','list.txt','-map','0:v:0','-c:v','copy','-video_track_timescale',String(1000*fps),'-movflags','+faststart','checked.mp4'],work);
    probe('checked.mp4',frames);
    const pts=run('ffprobe',['-v','error','-select_streams','v:0','-show_entries','frame=best_effort_timestamp','-of','csv=p=0','checked.mp4'],work,Math.max(120000,frames*100)).split(/\r?\n/).filter(s=>/^-?\d+/.test(s)).map(s=>Number(s.split(',')[0]));
    check(pts.length===frames&&pts.every((t,i)=>t===1000*i),'Missing, duplicate or irregular PTS');
    run('ffmpeg',['-v','error','-xerror','-i','checked.mp4','-f','null','-'],work,Math.max(120000,frames*100));
    check(plan.manifest===sha(manifest)&&plan.html===sha(page),'Inputs changed during render');
    fs.copyFileSync(path.join(work,'checked.mp4'),dst,fs.constants.COPYFILE_EXCL);
    fs.writeFileSync(receipt,JSON.stringify({...plan,stream:sig,verifiedPts:pts.length},null,2),{flag:'wx'});
    console.log(dst);
  } finally {
    for(const f of fs.readdirSync(work))if(/^(part\d+\.mp4(\.log)?|list\.txt|checked\.mp4)$/.test(f))fs.unlinkSync(path.join(work,f));
    if(!fs.readdirSync(work).length)fs.rmdirSync(work);
  }
}
render();
