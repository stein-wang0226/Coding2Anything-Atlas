import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {Presentation,PresentationFile} from '@oai/artifact-tool';

const [dest,tools,python] = process.argv.slice(2);
const utils = await import(pathToFileURL(path.join(tools,'artifact_tool_utils.mjs')).href);
const cfg = JSON.parse(await fs.readFile(path.join(dest,'spec.json'),'utf8'));
const root = path.resolve(dest,'../..');
const font = utils.resolvePresentationFont({fontFamily:'Alibaba PuHuiTi'});
const book = Presentation.create({slideSize:{width:1280,height:720}});
const ink='#123538', green='#116F6C', paper='#F8F6ED';
const files = name => path.join(root,name);

function page(source,fill=paper){
  const s = book.slides.add();
  s.background.fill=fill;
  s.speakerNotes.text=source;
  return s;
}

function text(s,left,top,width,height,content,fontSize,color=ink,bold=false){
  const t=s.shapes.add({geometry:'textbox',position:{left,top,width,height},
    fill:'none',line:{fill:'none',width:0}});
  t.text=content;
  t.text.style={typeface:font,fontSize,color,bold,verticalAlignment:'middle'};
}

async function image(s,file,left,top,width,height){
  const blob=await fs.readFile(files(file));
  s.images.add({blob,contentType:'image/png',alt:file,fit:'contain',position:{left,top,width,height}});
}

const cover=page('flight / frame.png · 第 83 帧，Blender 原始渲染。',ink);
text(cover,58,170,390,134,cfg.title,94,'#FFF5DF',true);
text(cover,63,336,370,130,'海上拱廊的运镜、建筑与灯具设计',32,'#F2C486');
await image(cover,'flight/frame.png',466,135,800,450);

const graph=page('trajectory / flight.csv 与 tidal.csv。五个关键帧按等距类别展示。');
text(graph,58,44,1170,82,'两版动画保留了同一条相机轨迹',49,ink,true);
text(graph,60,140,1150,60,'相机先降到水面附近，再抬升至灯塔前方。',27,green);
text(graph,60,244,720,58,'相机高度（场景单位）',24,ink,true);
const lines=(await fs.readFile(files('trajectory/flight.csv'),'utf8')).trim().split('\n');
const frames=[1,41,83,115,144];
const values=frames.map(i=>Number(Number(lines[i].split(',')[14]).toFixed(2)));
const chart=graph.charts.add('line',{position:{left:68,top:320,width:700,height:310},
  categories:frames.map(i=>'第 '+i+' 帧'),series:[{name:'相机高度',values,fill:green,line:{fill:green,width:5}}],
  chartFill:paper,plotAreaFill:paper,hasLegend:false,xAxis:{textStyle:{fontSize:16}},
  yAxis:{min:0,max:4.6,numberFormatCode:'0.0',textStyle:{fontSize:16}},
  dataLabels:{showValue:true,position:'top',textStyle:{fontSize:19,bold:true,color:ink}}});
utils.applyPresentationChartFont(chart,{fontFamily:font});
text(graph,836,286,387,115,'144 帧',65,green,true);
text(graph,840,419,354,174,'逐帧比对两份工程，相机的位置、朝向和焦距全部一致。',26);
text(graph,60,650,1160,42,'折线仅标示五个关键帧。实际运动由 Blender 在关键帧之间插值。',18,'#476865');

async function design(folder,name,heading,lead,body){
  const s=page(folder+' / '+name+'.png · 概念模型，未做工程认证。');
  text(s,54,62,1160,83,heading,47,ink,true);
  await image(s,folder+'/'+name+'.png',55,192,740,493);
  text(s,838,229,387,98,lead,38,green,true);
  text(s,840,351,356,268,body,25);
}

const grid=JSON.parse(await fs.readFile(files('pavilion/grid.json'),'utf8'));
const shade=JSON.parse(await fs.readFile(files('lantern/spec.json'),'utf8'));
await design('pavilion','pavilion','柱网决定了遮阳廊的开间',
  grid.axes+' 道柱轴线','相邻柱轴线间隔 '+grid.pitch/1000+' 米，横向柱心距为 '+grid.span/1000+' 米。两侧挑檐之间留出格栅采光带。');
await design('lantern','shade','螺旋肋纹沿灯罩曲面展开',
  shade.ribs+' 道肋纹','灯罩高 '+shade.height+' 毫米，底部直径 '+shade.radius*2+' 毫米。青色釉面与黄铜色收边呼应拱廊的配色。');

async function publish(){
  const candidatePath=path.resolve('candidate.pptx');
  await (await PresentationFile.exportPptx(book)).save(candidatePath);
  await fs.mkdir('output');
  await utils.finalizePresentation({
    workspaceDir:process.cwd(),candidatePath,finalPath:path.resolve('output/showcase.pptx'),
    pythonExecutable:python,
    integrityValidatorPath:path.join(tools,'inspect_presentation_package_integrity.py'),
    layoutValidatorPath:path.join(tools,'inspect_presentation_layout_geometry.py'),
    layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit'],
    explicitTotalSlideCount:4,requiredNativeChartOwnerSlides:[2],materializeLiteralChartWorkbooks:true,
    fontPolicy:{basis:'design',families:[font]},verifyArtifactToolImport:true,
    receiptPath:path.resolve('validation.json')
  });
}
await publish();
await fs.copyFile('output/showcase.pptx',path.join(dest,'showcase.pptx'));
