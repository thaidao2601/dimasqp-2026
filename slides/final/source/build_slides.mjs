// From the repository root: node slides/final/source/build_slides.mjs [output.pptx]
// Requires @oai/artifact-tool (local installation or RUNTIME_NODE_MODULES).
// Redraw the confidence-interval figure first with python scripts/final_figures.py.
import fs from 'node:fs/promises';
import path from 'node:path';
import {createRequire} from 'node:module';
import {fileURLToPath, pathToFileURL} from 'node:url';
const root = fileURLToPath(new URL('../../../',import.meta.url));
const nodeModules = process.env.RUNTIME_NODE_MODULES || process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES;
const resolve = createRequire(nodeModules ? path.resolve(nodeModules,'__local__.cjs') : import.meta.url);
const {FileBlob,PresentationFile} = await import(pathToFileURL(resolve.resolve('@oai/artifact-tool')));
const deck=await PresentationFile.importPptx(await FileBlob.load(path.join(root,'slides/templates/group_presentation.pptx')));
const N='#16386C', B='#0075B5', T='#146D64', K='#172C43', G='#4E6479', P='#ECF4FA', W='#FFFFFF';
const officialRepo='https://github.com/DimABSA/DimABSA2026';
const projectRepo='https://github.com/thaidao2601/dimasqp-2026';
function projectFile(relativePath) {
  return projectRepo+'/blob/main/'+relativePath;
}
const paper='https://aclanthology.org/2026.semeval-1.452/';
const devSummary='reports/final/joint_training_dev.md';
const members=['Đào Quang Thái','Nguyễn Quang Huy','Hoàng Đường Anh Tú'];
const sections=[
  {first:3,last:5,title:'Bài toán và dữ liệu',detail:'Bộ bốn cảm xúc, hai miền Laptop và Restaurant, cách tính cF1.'},
  {first:6,last:10,title:'Phương pháp và thí nghiệm',detail:'Từ FLAN-T5 đến hệ B dùng BM25 và hệ I dự đoán lại Valence và Arousal.'},
  {first:11,last:15,title:'Kết quả thực nghiệm',detail:'So sánh học riêng và học chung trên dev, test và đối chiếu với các đội SemEval.'},
  {first:16,last:20,title:'Thảo luận và kết luận',detail:'Các hướng đã khảo sát, đóng góp của nhóm, hướng phát triển và trao đổi.'}
];
const nf='Calibri';
function label(s,name,txt,x,y,w,h,size=27,opts={}) {
  const shape=s.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{width:0,fill:'none'}});
  shape.text=txt;
  shape.text.style={typeface:opts.light?'Calibri Light':nf,fontSize:size,color:opts.color||K,bold:!!opts.bold,alignment:opts.align||'left',verticalAlignment:'top',autoFit:'none',wrap:'square',insets:0};
  return shape;
}
function titledSlide(page,txt) {
  const s=deck.slides.getItem(page-1);
  const section=sections.find(part=>page>=part.first && page<=part.last);
  if(section) label(s,'section-title',section.title,100,69,880,28,19,{bold:true,color:B});
  label(s,'slide-title',txt,100,104,1060,61,44,{light:true,color:N});
  label(s,'page-number',String(page).padStart(2,'0'),1146,599,54,35,20,{align:'right',color:G});
  return s;
}
function caption(s,txt,y=520){label(s,'reading',txt,100,y,1080,66,26,{color:N});}
function textPair(s,idx,head,body,x,y,w=1030) {
  label(s,'head-'+idx,head,x,y,w,43,30,{bold:true,color:B});
  label(s,'body-'+idx,body,x,y+45,w,82,26);
}
function table(s,rows,ws,{x=100,y=216,h=245,size=25,accent=[],numeric=[],bestRowsByColumn}={}) {
  const width=ws.reduce((a,b)=>a+b,0);
  const tab=s.tables.add({rows:rows.length,columns:ws.length,left:x,top:y,width,height:h,columnWidths:ws,values:rows});
  tab.borders.assign({fill:'#B9CCD9',width:.8,style:'solid'});
  rows.forEach((row,i)=>{
    tab.rows[i].height=h/rows.length;
    row.forEach((_,j)=>{
      const c=tab.getCell(i,j);c.fill=!i?N:accent.includes(i)?P:W;
      const emphasize=bestRowsByColumn && j>0 ? bestRowsByColumn[j-1]===i : accent.includes(i);
      c.text.style={typeface:nf,fontSize:size,bold:!i||emphasize,color:i?K:W,alignment:numeric.includes(j)?'right':'left',verticalAlignment:'middle',autoFit:'none',wrap:'square',insets:{left:13,right:13,top:5,bottom:5}};
    });
  });
  return tab;
}
function notes(s,txt,refs=[]) {
  const urls=refs.map(ref=>ref.startsWith('https://') ? ref : projectFile(ref));
  s.speakerNotes.text=[txt,...urls].join('\n\n');
}
function linkLabel(s,name,text,url,x,y,w,h,size,align='left') {
  const shape=label(s,name,text,x,y,w,h,size,{color:B,align});
  shape.text.get(text).link={uri:url,isExternal:true};
}
function sourceLink(s,path) {
  const filename=path.split('/').pop();
  linkLabel(s,'github-source',filename,projectFile(path),650,577,473,34,19,'right');
}
function block(s,idx,head,sub,x,y,w,fill,color) {
  const box=s.shapes.add({name:'flow-'+idx,geometry:'roundRect',position:{left:x,top:y,width:w,height:115},fill,line:{fill:color,width:1.8}});
  label(s,'flow-title-'+idx,head,x+10,y+19,w-20,35,28,{bold:true,color,align:'center'});
  label(s,'flow-desc-'+idx,sub,x+8,y+59,w-16,41,22,{align:'center'});
}
async function clear(i) {
  const q=await deck.inspect({select:'$.slides['+i+'].elements[*]',include:['id']});
  if(q.recordCount)deck.delete(q.records.map(e=>e.id));
}
deck.slides.keep([0,1]);
await clear(0);await clear(1);
const page2=deck.slides.getItem(1);
page2.setLayout(deck.layouts.items.find(l=>l.name==='Title Only'));
const slideCount=sections.at(-1).last;
for(let i=2;i<slideCount;i++)page2.duplicate();
const s=n=>deck.slides.getItem(n-1);
{
const p=s(1);
label(p,'cover-type','BÁO CÁO CUỐI KỲ',130,126,1020,49,29,{color:B,bold:true,align:'center'});
label(p,'cover-title','Trích xuất bộ bốn cảm xúc\ntheo khía cạnh',120,197,1040,148,62,{color:N,light:true,align:'center'});
label(p,'cover-topic','FLAN-T5 kết hợp BM25 và hồi quy Valence–Arousal',125,368,1030,55,31,{align:'center'});
label(p,'cover-track','SemEval-2026 Task 3  ·  Track A, Subtask 3',150,429,980,45,26,{color:G,align:'center'});
label(p,'group','Nhóm 13',170,481,940,36,25,{color:B,bold:true,align:'center'});
label(p,'members',members.join('   ·   '),115,524,1050,43,29,{color:N,align:'center'});
linkLabel(p,'project-repository','github.com/thaidao2601/dimasqp-2026',projectRepo,280,570,720,36,22,'center');
notes(p,'Hai câu hỏi dẫn dắt bài trình bày. Thay riêng hai giá trị cảm xúc có tăng cF1 không? Khi học chung, liệu một miền có mất điểm?',[projectRepo,paper]);
}
{
const p=titledSlide(2,'Nội dung trình bày');
sections.forEach(({first,last,title,detail},i)=>{
  const y=177+94*i;
  label(p,'agenda-title-'+first,title,100,y,840,43,32,{bold:true,color:N});
  label(p,'agenda-pages-'+first,'Trang '+first+'–'+last,970,y+3,195,36,24,{align:'right',color:B});
  label(p,'agenda-detail-'+first,detail,100,y+43,1050,42,24,{color:K});
});
notes(p,'Bắt đầu bằng một câu đánh giá có hai bộ cảm xúc. Khi trình bày hai hệ B và I, tập trung vào hai câu hỏi: dự đoán lại VA giúp được bao nhiêu và học chung có lợi cho từng miền hay không?');
}
{
const p=titledSlide(3,'Một câu có thể mang nhiều bộ cảm xúc');
label(p,'review','“Food and coffee are great”',100,195,1060,62,38,{light:true,color:B});
table(p,[['Khía cạnh (A)','Nhóm (C)','Nhận xét (O)','V / A'],['Food','FOOD#QUALITY','great','7,67 / 7,83'],['coffee','DRINKS#QUALITY','great','7,67 / 8,00']],[235,337,258,250],{y:277,h:167,numeric:[3]});
caption(p,'Valence đo chiều tiêu cực–tích cực. Arousal đo mức kích hoạt. Cả hai nằm trên thang 1–9.',476);
notes(p,'Câu thực từ dev Restaurant, ID rest26_asqp_dev_1. “great” cùng đánh giá thức ăn và cà phê, nhưng mỗi thực thể có một Category và một cặp VA riêng.',[officialRepo]);
}
{
const p=titledSlide(4,'Hai miền có độ phủ nhãn rất khác nhau');
table(p,[['Dữ liệu tiếng Anh','Laptop','Restaurant'],['Câu train gốc','4.076','2.284'],['Câu / bộ train sau lọc','2.284 / 3.264','1.448 / 2.425'],['Category trong train tường minh','109','13'],['Câu / bộ chuẩn trên dev','200 / 317','200 / 408'],['Câu test dành để đánh giá cuối','1.000','1.000']],[500,290,290],{y:190,h:308,size:24,accent:[3],numeric:[1,2]});
caption(p,'Bộ sinh học từ các bộ có cả Aspect và Opinion tường minh. Khi chấm dev, scorer đọc toàn bộ 400 ID.',520);
notes(p,'Các bộ trùng khóa A/C/O trong cùng câu train được gộp, trung bình từng chiều VA. Laptop có 67 Category với tối đa 10 bộ train; Restaurant có một Category như vậy. Phân bố khác nhau là động cơ để kiểm tra riêng từng miền.',[officialRepo]);
}
{
const p=titledSlide(5,'cF1 chấm cả cấu trúc và khoảng cách VA');
textPair(p,1,'1. Ghép bộ theo A/C/O','Một bộ chỉ đóng góp điểm khi Aspect, Category và Opinion khớp với nhãn chuẩn trong cùng câu.',100,183);
textPair(p,2,'2. Tính điểm cho bộ đã ghép','Điểm bộ = 1 − khoảng cách Euclid giữa hai cặp VA / √128.',100,319);
textPair(p,3,'3. Tính cF1 của cả tập','cF1 = 2 × tổng điểm các bộ khớp / (số bộ dự đoán + số bộ chuẩn). Các bảng trình bày cF1 trên thang 100.',100,437);
notes(p,'Ví dụ có một bộ chuẩn, một dự đoán đúng cấu trúc và lệch một đơn vị ở Arousal. Bộ ấy đạt 91,16 điểm trên thang 100. Nếu sinh dư thêm một bộ sai cấu trúc, cF1 còn 60,77.',[paper,officialRepo]);
}
{
const p=titledSlide(6,'Từ mốc giữa kỳ đến lựa chọn BM25');
label(p,'chart-statement','Số bộ khớp A/C/O trên 317 bộ chuẩn ở Laptop dev',100,174,1090,45,27,{color:G});
const categories=['FLAN-T5','+ hồi quy VA','+ tần suất','+ BM25'];
p.charts.add('bar',{position:{left:98,top:222,width:683,height:285},title:'Số bộ khớp A/C/O',titlePlacement:'none',categories,series:[{name:'Bộ khớp',categories,values:[92,92,95,100],fill:B}],hasLegend:false,barOptions:{direction:'column',grouping:'clustered',gapWidth:85},xAxis:{textStyle:{typeface:nf,fontSize:17}},yAxis:{min:0,max:120,majorUnit:30,textStyle:{typeface:nf,fontSize:16}},dataLabels:{showValue:true,position:'outEnd',textStyle:{typeface:nf,fontSize:18,bold:true}},chartFill:W});
label(p,'gain','+2,55',806,243,347,91,68,{color:T,bold:true});
label(p,'gain-unit','điểm cF1 với BM25',808,330,356,42,28,{color:N,bold:true});
label(p,'raw','28,50 → 31,05\ntrên Laptop dev',808,385,340,97,28);
caption(p,'Đối chứng xáo ứng viên qua 5 seed đạt 26,84–28,89 cF1. Chọn ví dụ theo BM25 cho 100 bộ đúng.',522);
sourceLink(p,'docs/research_history.md');
notes(p,'Các cột cùng dùng một bộ sinh full. Hồi quy VA giữa kỳ tăng cF1 từ 28,50 lên 29,29 nhưng giữ nguyên 92 bộ đúng. Sửa theo tần suất đạt 29,39. BM25 vượt năm lần đối chứng xáo ứng viên. Thử pilot ban đầu trên 256 câu train đạt 18,63 cF1.', ['docs/research_history.md']);
}
{
const p=titledSlide(7,'Hệ B giữ VA do FLAN-T5 sinh');
block(p,1,'Câu đánh giá','Câu + tên miền',100,231,255,P,N);
block(p,2,'FLAN-T5-base','Sinh danh sách bộ',412,231,289,P,N);
block(p,3,'BM25','Xét sửa Attribute',759,231,325,'#E0F1ED',T);
label(p,'arrow-a','→',357,259,55,66,40,{align:'center',color:G});label(p,'arrow-b','→',701,259,57,66,40,{align:'center',color:G});
textPair(p,1,'Quy tắc để đổi Attribute','Lấy 5 văn bản train gần nhất trong cùng miền và Entity. Nếu ít nhất 4 ví dụ cùng chọn một Attribute, cập nhật phần sau dấu #.',100,393);
sourceLink(p,'scripts/refine_attributes_bm25.py');
notes(p,'A/O và câu được dùng làm truy vấn với trọng số token 2 cho từng trường A/O và 1 cho câu. Bỏ văn bản trùng câu đích và yêu cầu năm văn bản khác nhau. Các cặp có nhiều Category được giữ để bảo toàn khả năng cùng hợp lệ.', ['docs/final_protocol.md','scripts/refine_attributes_bm25.py']);
}
{
const p=titledSlide(8,'Các thử nghiệm sau khi chọn BM25');
table(p,[['Phương pháp trên dev','Laptop','Restaurant'],['B · prompt gốc + BM25','31,05','67,17'],['Prompt cú pháp + BM25','30,43','65,88'],['B + bộ sửa toàn bộ Category','31,05','66,54'],['B + cặp mới từ checkpoint cú pháp','31,22','67,48']],[636,216,228],{y:198,h:254,size:25,accent:[1],numeric:[1,2]});
caption(p,'Ghép cặp tăng nhẹ cF1 nhưng giảm độ chính xác ở cả hai miền. Khoảng tin cậy của cả hai mức tăng đều chứa 0.',482);
sourceLink(p,'reports/experiments/category_repair_dev.md');
notes(p,'Bộ sửa Category ở Restaurant đổi 22 nhãn, sửa đúng 5 và làm hỏng 8. Phép ghép dùng hai checkpoint đã huấn luyện. Laptop chỉ có 5 bộ đúng trong 26 bộ thêm, Restaurant có 15 trong 37. Lấy mẫu sinh nhiều lần và bỏ phiếu của nchellwig là phương án tham khảo, chưa có kết quả chạy của nhóm.',['reports/experiments/laptop_dev_ablation.md','reports/experiments/restaurant_dev_ablation.md','reports/experiments/category_repair_dev.md','notebooks/02_category_repair_dev.ipynb','https://aclanthology.org/2026.semeval-1.6/']);
}
{
const p=titledSlide(9,'Hệ I dự đoán lại Valence và Arousal');
textPair(p,1,'Đầu vào của hồi quy','Với mỗi bộ B tìm được, ghép câu, cặp Aspect–Opinion và Category sau BM25.',100,183);
textPair(p,2,'Đặc trưng và đầu dự đoán','Encoder FLAN-T5 đóng băng. Ghép hai vector 768 chiều với mã Category; MLP 128 chiều dự đoán Valence và Arousal.',100,307);
textPair(p,3,'Đối chứng I so với B','Cùng ID, số bộ và khóa A/C/O. Mọi thay đổi cF1 trong từng cặp so sánh đều đến từ VA.',100,443);
sourceLink(p,'notebooks/03_va_regression_dev.ipynb');
notes(p,'Đầu MLP dùng GELU, dropout 0,1, hai đầu ra sigmoid, Smooth L1. Tách khoảng 80/20 theo nhóm văn bản trong train để chọn epoch của đầu VA. MeanVA dùng trung bình train chỉ đạt 29,42 và 65,66 khi học riêng. TeamLasse gợi ý thiết kế tách cấu trúc và VA.', ['notebooks/03_va_regression_dev.ipynb','https://aclanthology.org/2026.semeval-1.273/']);
}
{
const p=titledSlide(10,'Huấn luyện riêng và huấn luyện chung hai miền');
textPair(p,1,'Học riêng','Mỗi miền có một bộ sinh và một đầu VA. B riêng và I riêng dùng cùng kết quả trích xuất trong từng miền.',100,180);
textPair(p,2,'Học chung','Trộn train của hai miền theo tỷ lệ tự nhiên. Một bộ sinh và một đầu VA phục vụ cả Laptop và Restaurant. BM25 vẫn tra theo miền.',100,310);
textPair(p,3,'Đánh giá trên cùng 400 câu dev','Báo cF1 từng miền, micro gộp bộ và macro trung bình hai miền. Dùng seed 42 và 10.000 lần bootstrap ghép cặp theo câu.',100,456);
sourceLink(p,'notebooks/04_joint_training_dev.ipynb');
notes(p,'Chọn checkpoint bộ sinh chung bằng macro cF1 trên hai miền trước BM25. Chọn bước 1.600, dừng ở bước 2.200. Các khoảng tin cậy mô tả biến động theo câu khi giữ nguyên checkpoint, chưa đo biến động khi thay seed.', ['notebooks/04_joint_training_dev.ipynb',devSummary]);
}
{
const p=titledSlide(11,'I chung đạt 53,50 cF1 micro trên dev');
label(p,'dev-context','400 câu dev tiếng Anh · seed 42',100,177,1080,48,27,{color:G});
table(p,[['Cấu hình','Laptop','Restaurant','Micro','Macro'],['B riêng','31,05','67,17','51,44','49,11'],['I riêng','31,85','69,06','52,86','50,46'],['B chung','33,26','67,47','52,51','50,37'],['I chung','33,97','68,67','53,50','51,32']],[310,190,200,190,190],{y:241,h:235,accent:[4],numeric:[1,2,3,4],bestRowsByColumn:[4,2,4,4]});
caption(p,'Trong cả hai chế độ, thêm hồi quy VA đều tăng điểm trên từng miền. Mức tăng micro khi học chung là +0,99 điểm.',493);
sourceLink(p,devSummary);
notes(p,'Micro dùng toàn bộ dự đoán và gold trong hai miền. Macro lấy trung bình hai cF1 miền. I chung có micro cao nhất trong bốn cấu hình, I riêng có điểm Restaurant cao nhất.',[devSummary]);
}
{
const p=titledSlide(12,'Trên dev, học chung giúp Laptop rõ hơn');
const img=await fs.readFile(path.join(root,'reports/final/figures/joint_intervals.png'));
p.images.add({blob:new Uint8Array(img),contentType:'image/png',alt:'Khoảng tin cậy 95% của hiệu số I chung trừ I riêng',position:{left:105,top:176,width:1030,height:355},fit:'contain'});
caption(p,'Laptop tăng 2,12 điểm. Restaurant giảm 0,39 điểm trên dev, với khoảng 95% từ −2,82 đến +1,94.',534);
notes(p,'Laptop có khoảng [+0,20; +4,22]. Restaurant có khoảng [−2,82; +1,94]. Micro gộp tăng 0,64 với khoảng [−0,92; +2,23]. Học chung chưa thể kết luận là tốt hơn cho mọi miền.',['scripts/final_figures.py',devSummary]);
}
{
const p=titledSlide(13,'Hồi quy cải thiện cả Valence và Arousal');
table(p,[['Học chung trên dev','Bộ khớp','MAE Valence · B → I','MAE Arousal · B → I'],['Laptop','108','0,637 → 0,523','0,756 → 0,562'],['Restaurant','283','0,666 → 0,537','0,796 → 0,668']],[267,148,329,336],{y:200,h:151,size:23,numeric:[1,2,3]});
label(p,'case','“Pretty simple and basic laptop”',100,389,1050,56,34,{color:B,light:true});
label(p,'case-reading','B chung gán 7,00 / 7,00 cho cả hai cụm. I chung đưa “Pretty simple” gần nhãn chuẩn hơn, còn “basic” xa hơn.',100,454,1070,96,28);
notes(p,'MAE thấp hơn là tốt hơn. Ví dụ lap26_asqp_dev_21 có cùng Aspect laptop và Category LAPTOP#GENERAL. Gold lần lượt 6,88 / 6,50 và 6,62 / 6,50. I dự đoán 6,51 / 6,54 và 6,00 / 6,19. MAE chỉ tính trên những bộ đã khớp A/C/O.',[devSummary]);
}
{
const p=titledSlide(14,'I chung đạt 42,07 cF1 micro trên test');
const testNotebook='05_final_test.ipynb';
const status=label(p,'test-context','2.000 câu test tiếng Anh · seed 42 · '+testNotebook,100,177,1080,48,27,{color:G});
status.text.get(testNotebook).link={uri:projectFile('notebooks/'+testNotebook),isExternal:true};
table(p,[['Cấu hình','Laptop','Restaurant','Micro','Macro'],['B riêng','24,80','53,70','40,14','39,25'],['I riêng','25,31','55,04','41,09','40,18'],['B chung','26,71','54,52','41,36','40,62'],['I chung','27,00','55,61','42,07','41,31']],[310,190,200,190,190],{y:241,h:235,accent:[4],numeric:[1,2,3,4]});
caption(p,'Trên cùng các bộ A/C/O, đầu VA tăng 0,71 điểm micro khi học chung. Khoảng tin cậy 95% từ +0,59 đến +0,84.',499);
notes(p,'Có 1.000 câu mỗi miền, tổng cộng 4.104 bộ chuẩn. Chấm lại 12 lượt trên dự đoán và nhãn test chính thức bằng scorer của BTC. B và I cùng chế độ có cùng A/C/O ở mọi ID. Khi học chung, có 1.646 bộ khớp. MAE Valence giảm từ 0,629 xuống 0,516 và MAE Arousal từ 0,723 xuống 0,596. Khoảng tin cậy được tính bổ sung bằng 10.000 mẫu bootstrap ghép cặp theo câu, seed 42, giữ nguyên checkpoint.', ['notebooks/05_final_test.ipynb','docs/guides/kaggle.md','docs/final_protocol.md']);
}
{
const p=titledSlide(15,'Đối chiếu với cuộc thi trên test');
table(p,[
  ['Hệ thống','Quy mô tham số (tỷ)','cF1 Laptop','cF1 Restaurant'],
  ['Baseline BTC · Qwen3-14B','14','15,29','26,73'],
  ['Baseline BTC · Kimi-K2 Thinking','1.000 tổng, 32 kích hoạt/token','27,95','37,46'],
  ['Nhóm 13 · I chung','0,248 (gồm đầu VA)','27,00','55,61'],
  ['TeamLasse','32 (bộ sinh) + XLM-R-large','30,49','59,37'],
  ['PALI','32 (Qwen3)','37,93','63,95'],
  ['nchellwig','27 (Gemma 3)','40,06','64,03'],
  ['Takoyaki','Gemini 3.0 Pro, chưa rõ quy mô','42,27','65,14']
],[350,372,160,198],{y:190,h:304,size:21,accent:[3],numeric:[2,3]});
caption(p,'I chung dùng khoảng 1/56 số tham số của Qwen3-14B và đạt cF1 cao hơn ở cả hai miền.',507);
notes(p,'cF1 trên thang 100. Quy mô của các đội theo mô hình công bố, gồm trọng số nền kể cả khi dùng LoRA. TeamLasse có thêm XLM-RoBERTa-large cho VA. Bài Takoyaki nêu tên mô hình và không nêu số tham số. Với I chung, đếm trên checkpoint được 247.577.856 tham số FLAN-T5 và 212.354 tham số đầu VA, tổng 247.790.210. BM25 dùng chỉ mục theo miền. So với Kimi, I chung thấp hơn 0,95 điểm ở Laptop và cao hơn 18,15 ở Restaurant. Khoảng cách tới Takoyaki lần lượt là 15,27 và 9,53 điểm. Tỷ lệ 56 lần chỉ mô tả quy mô tham số.',['https://aclanthology.org/2026.semeval-1.452.pdf#page=22','https://huggingface.co/moonshotai/Kimi-K2-Thinking','https://aclanthology.org/2026.semeval-1.273/','https://aclanthology.org/2026.semeval-1.93/','https://aclanthology.org/2026.semeval-1.6/','https://aclanthology.org/2026.semeval-1.219/']);
}
{
const p=titledSlide(16,'Các hướng đã khảo sát thêm');
textPair(p,1,'Tạo thêm ứng viên','Sinh 5 lần rồi bỏ phiếu theo bộ, giải mã beam để giữ nhiều chuỗi, hoặc tìm trực tiếp đoạn văn bản chứa Aspect và Opinion.',100,184);
textPair(p,2,'Kiểm soát các bộ dự đoán thừa','Học một bộ lọc trên các ứng viên bổ sung trước khi ghép với đầu ra của B.',100,327);
textPair(p,3,'Đưa truy hồi vào đầu vào','Chèn ví dụ BM25 vào prompt trước khi FLAN-T5 sinh bộ. Các hướng trên mới dừng ở khảo sát hoặc thiết kế.',100,450);
notes(p,'Ý tưởng lấy mẫu và bỏ phiếu tham khảo nchellwig. Năm lượt là phương án nhóm cân nhắc. Phép ghép hai checkpoint ở phần thử nghiệm sau khi chọn BM25 có dự đoán và điểm dev riêng.',['docs/research_history.md','https://aclanthology.org/2026.semeval-1.6/']);
}
{
const p=titledSlide(17,'Phân công của nhóm');
table(p,[['Thành viên','Triển khai và viết báo cáo','Tỷ lệ'],[members[0],'Dữ liệu, scorer, FLAN-T5 và mốc giữa kỳ.','1/3'],[members[1],'BM25, đối chứng hậu xử lý và phân tích lỗi cấu trúc.','1/3'],[members[2],'Hồi quy VA, học chung, đánh giá và tổng hợp kết quả.','1/3']],[270,686,124],{y:219,h:232,size:25,numeric:[2]});
caption(p,'Phân công tạm. Cả ba thành viên cùng kiểm tra số liệu và rà soát báo cáo, slide.',490);
notes(p,'Phụ lục A của báo cáo trình bày phần đóng góp của từng thành viên.');
}
{
const p=titledSlide(18,'Kết luận từ dev và test');
textPair(p,1,'BM25 giúp khôi phục các bộ bị sai Attribute','Trên dev, với bộ sinh học riêng, số bộ A/C/O khớp tăng từ 92 lên 100 ở Laptop và từ 276 lên 282 ở Restaurant.',100,177);
textPair(p,2,'Đầu VA chỉ thêm 0,086% tham số so với B chung','Học thêm 212.354 tham số giúp tăng 0,99 điểm cF1 micro trên dev và 0,71 điểm trên test, với cùng các bộ A/C/O.',100,309);
textPair(p,3,'Học chung giúp Laptop trên cả dev và test','I chung hơn I riêng 1,69 điểm ở Laptop test. Ở Restaurant, chênh lệch đổi từ −0,39 trên dev sang +0,57 trên test, với cả hai khoảng 95% đều chứa 0.',100,438);
notes(p,'Trên test, I chung hơn I riêng 0,98 điểm micro, khoảng bootstrap ghép cặp 95% từ +0,19 đến +1,78. Khoảng theo miền là [+0,59; +2,81] ở Laptop và [−0,58; +1,72] ở Restaurant. Đây là biến thiên theo câu tại một seed huấn luyện. Phép đo riêng đóng góp BM25 được thực hiện trên dev.',[devSummary,'notebooks/05_final_test.ipynb']);
}
{
const p=titledSlide(19,'Hướng phát triển cho tìm bộ và dự đoán VA');
textPair(p,1,'Pre · Tìm thêm cặp Aspect–Opinion','Đưa ví dụ cùng miền do BM25 chọn từ tập train vào prompt. Đo recall A/O trên các câu Laptop có nhiều bộ.',100,177);
textPair(p,2,'In · Dự đoán Valence và Arousal theo từng Opinion','Bổ sung ngữ cảnh quanh Opinion vào đầu hồi quy, chẳng hạn “not very good”. So MAE của V và A trên cùng các bộ khớp.',100,307);
textPair(p,3,'Post · Lọc các bộ bổ sung','Dùng bộ lọc để chọn ứng viên trước khi ghép vào B. Đếm số bộ đúng thêm, số bộ sai thêm và so F1 A/C/O trên dev.',100,443);
notes(p,'Đây là ba thí nghiệm đề xuất. Pre thay đổi prompt trước khi sinh. In thay đổi đặc trưng khi học đầu VA của I, giữ cố định danh sách bộ để đo tác động riêng. Post kiểm tra ứng viên từ bộ trích cụm từ sau bước sinh. So bộ lọc với ghép toàn bộ ứng viên và với B gốc. Chọn phương án trên dev, lặp qua nhiều seed, ghi thời gian mỗi câu và VRAM trên cùng GPU.',['docs/research_history.md','reports/experiments/laptop_dev_ablation.md']);
}
{
const p=s(20);
label(p,'closing-title','Cảm ơn thầy cô và các bạn',100,208,1080,94,55,{light:true,color:N,align:'center'});
label(p,'closing-invitation','Nhóm 13 xin lắng nghe câu hỏi và góp ý.',120,316,1040,60,31,{align:'center'});
linkLabel(p,'closing-repository','github.com/thaidao2601/dimasqp-2026',projectRepo,250,424,780,47,25,'center');
label(p,'page-number','20',1146,599,54,35,20,{align:'right',color:G});
notes(p,'Mời thầy cô và các bạn trao đổi. Kho mã chứa notebook, số liệu dev và test của nhóm.',[projectRepo]);
}
const target=path.resolve(process.argv[2] || path.join(root,'slides/final/group_13_dimasqp_final_slides.pptx'));
await fs.mkdir(path.dirname(target),{recursive:true});
await (await PresentationFile.exportPptx(deck)).save(target);
if(process.env.SLIDE_PREVIEWS){
  await fs.mkdir(process.env.SLIDE_PREVIEWS,{recursive:true});
  for(let i=0;i<slideCount;i++){
    const png=await deck.export({slide:s(i+1),format:'png',scale:1});
    await fs.writeFile(path.join(process.env.SLIDE_PREVIEWS,'slide-'+String(i+1).padStart(2,'0')+'.png'),new Uint8Array(await png.arrayBuffer()));
  }
}
console.log(target, deck.slides.items.length);
