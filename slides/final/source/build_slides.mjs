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
const repo='https://github.com/DimABSA/DimABSA2026';
const paper='https://aclanthology.org/2026.semeval-1.452/';
const local='outputs/experiments/joint_training/runs/joint_full_plain_seed42/comparison/dev_results.zip';
const nf='Calibri';
function label(s,name,txt,x,y,w,h,size=27,opts={}) {
  const shape=s.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{width:0,fill:'none'}});
  shape.text=txt;
  shape.text.style={typeface:opts.light?'Calibri Light':nf,fontSize:size,color:opts.color||K,bold:!!opts.bold,alignment:opts.align||'left',verticalAlignment:'top',autoFit:'none',wrap:'square',insets:0};
  return shape;
}
function title(s,txt,page) {
  label(s,'slide-title',txt,100,101,1020,64,44,{light:true,color:N});
  label(s,'page-number',String(page).padStart(2,'0'),1146,599,54,35,20,{align:'right',color:G});
}
function caption(s,txt,y=520){label(s,'reading',txt,100,y,1080,66,26,{color:N});}
function textPair(s,idx,head,body,x,y,w=1030) {
  label(s,'head-'+idx,head,x,y,w,43,30,{bold:true,color:B});
  label(s,'body-'+idx,body,x,y+45,w,82,26);
}
function table(s,rows,ws,{x=100,y=216,h=245,size=25,accent=[]}={}) {
  const width=ws.reduce((a,b)=>a+b,0);
  const tab=s.tables.add({rows:rows.length,columns:ws.length,left:x,top:y,width,height:h,columnWidths:ws,values:rows});
  tab.borders.assign({fill:'#B9CCD9',width:.8,style:'solid'});
  rows.forEach((row,i)=>{
    tab.rows[i].height=h/rows.length;
    row.forEach((_,j)=>{
      const c=tab.getCell(i,j);c.fill=!i?N:accent.includes(i)?P:W;
      c.text.style={typeface:nf,fontSize:size,bold:!i||accent.includes(i),color:i?K:W,alignment:'left',verticalAlignment:'middle',autoFit:'none',wrap:'square',insets:{left:13,right:9,top:5,bottom:5}};
    });
  });
  return tab;
}
function notes(s,txt,refs=[]) {s.speakerNotes.text=[txt,...refs].join('\n\n');}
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
const slideCount=17;
for(let i=2;i<slideCount;i++)page2.duplicate();
const s=n=>deck.slides.getItem(n-1);
{
const p=s(1);
label(p,'cover-type','BÁO CÁO CUỐI KỲ',130,126,1020,49,29,{color:B,bold:true,align:'center'});
label(p,'cover-title','Trích xuất bộ bốn cảm xúc\ntheo khía cạnh',120,197,1040,148,62,{color:N,light:true,align:'center'});
label(p,'cover-topic','FLAN-T5 kết hợp BM25 và hồi quy Valence–Arousal',125,368,1030,55,31,{align:'center'});
label(p,'cover-track','SemEval-2026 Task 3  ·  Track A, Subtask 3',150,429,980,45,26,{color:G,align:'center'});
label(p,'group','Nhóm 13   ·   TV1, TV2, TV3',170,523,940,48,27,{color:B,bold:true,align:'center'});
notes(p,'Hai câu hỏi dẫn dắt bài trình bày. Thay riêng hai giá trị cảm xúc có tăng cF1 không? Khi học chung, liệu một miền có mất điểm?',[paper]);
}
{
const p=s(2);title(p,'Một câu có thể mang nhiều bộ cảm xúc',2);
label(p,'review','“Food and coffee are great”',100,195,1060,62,38,{light:true,color:B});
table(p,[['Khía cạnh (A)','Nhóm (C)','Nhận xét (O)','V / A'],['Food','FOOD#QUALITY','great','7,67 / 7,83'],['coffee','DRINKS#QUALITY','great','7,67 / 8,00']],[235,337,258,250],{y:277,h:167});
caption(p,'Valence đo chiều tiêu cực–tích cực. Arousal đo mức kích hoạt. Cả hai nằm trên thang 1–9.',476);
notes(p,'Câu thực từ dev Restaurant, ID rest26_asqp_dev_1. “great” cùng đánh giá thức ăn và cà phê, nhưng mỗi thực thể có một Category và một cặp VA riêng.',[repo]);
}
{
const p=s(3);title(p,'Hai miền có độ phủ nhãn rất khác nhau',3);
table(p,[['Dữ liệu tiếng Anh','Laptop','Restaurant'],['Câu train gốc','4.076','2.284'],['Câu / bộ train sau lọc','2.284 / 3.264','1.448 / 2.425'],['Category trong train tường minh','109','13'],['Câu / bộ chuẩn trên dev','200 / 317','200 / 408'],['Câu test dành để đánh giá cuối','1.000','1.000']],[500,290,290],{y:190,h:308,size:24,accent:[3]});
caption(p,'Bộ sinh học từ các bộ có cả Aspect và Opinion tường minh. Khi chấm dev, scorer đọc toàn bộ 400 ID.',520);
notes(p,'Các bộ trùng khóa A/C/O trong cùng câu train được gộp, trung bình từng chiều VA. Laptop có 67 Category với tối đa 10 bộ train; Restaurant có một Category như vậy. Phân bố khác nhau là động cơ để kiểm tra riêng từng miền.',[repo]);
}
{
const p=s(4);title(p,'cF1 chấm cả cấu trúc và khoảng cách VA',4);
textPair(p,1,'1. Ghép bộ theo A/C/O','Một bộ chỉ đóng góp điểm khi Aspect, Category và Opinion khớp với nhãn chuẩn trong cùng câu.',100,183);
textPair(p,2,'2. Tính điểm cho bộ đã ghép','Điểm bộ = 1 − khoảng cách Euclid giữa hai cặp VA / √128.',100,319);
textPair(p,3,'3. Tính cF1 của cả tập','cF1 = 2 × tổng điểm các bộ khớp / (số bộ dự đoán + số bộ chuẩn). Các bảng trình bày cF1 trên thang 100.',100,437);
notes(p,'Ví dụ có một bộ chuẩn, một dự đoán đúng cấu trúc và lệch một đơn vị ở Arousal. Bộ ấy đạt 91,16 điểm trên thang 100. Nếu sinh dư thêm một bộ sai cấu trúc, cF1 còn 60,77.',[paper,repo]);
}
{
const p=s(5);title(p,'Từ mốc giữa kỳ đến lựa chọn BM25',5);
label(p,'chart-statement','Số bộ khớp A/C/O trên 317 bộ chuẩn ở Laptop dev',100,174,1090,45,27,{color:G});
const categories=['FLAN-T5','+ hồi quy VA','+ tần suất','+ BM25'];
p.charts.add('bar',{position:{left:98,top:222,width:683,height:285},title:'Số bộ khớp A/C/O',titlePlacement:'none',categories,series:[{name:'Bộ khớp',categories,values:[92,92,95,100],fill:B}],hasLegend:false,barOptions:{direction:'column',grouping:'clustered',gapWidth:85},xAxis:{textStyle:{typeface:nf,fontSize:17}},yAxis:{min:0,max:120,majorUnit:30,textStyle:{typeface:nf,fontSize:16}},dataLabels:{showValue:true,position:'outEnd',textStyle:{typeface:nf,fontSize:18,bold:true}},chartFill:W});
label(p,'gain','+2,55',806,243,347,91,68,{color:T,bold:true});
label(p,'gain-unit','điểm cF1 với BM25',808,330,356,42,28,{color:N,bold:true});
label(p,'raw','28,50 → 31,05\ntrên Laptop dev',808,385,340,97,28);
caption(p,'Đối chứng xáo ứng viên qua 5 seed đạt 26,84–28,89 cF1. Chọn ví dụ theo BM25 cho 100 bộ đúng.',522);
notes(p,'Các cột cùng dùng một bộ sinh full. Hồi quy VA giữa kỳ tăng cF1 từ 28,50 lên 29,29 nhưng giữ nguyên 92 bộ đúng. Sửa theo tần suất đạt 29,39. BM25 vượt năm lần đối chứng xáo ứng viên. Thử pilot ban đầu trên 256 câu train đạt 18,63 cF1.', ['docs/research_history.md']);
}
{
const p=s(6);title(p,'Pipeline B giữ VA do FLAN-T5 sinh',6);
block(p,1,'Câu đánh giá','Câu + tên miền',100,231,255,P,N);
block(p,2,'FLAN-T5-base','Sinh danh sách bộ',412,231,289,P,N);
block(p,3,'BM25','Xét sửa Attribute',759,231,325,'#E0F1ED',T);
label(p,'arrow-a','→',357,259,55,66,40,{align:'center',color:G});label(p,'arrow-b','→',701,259,57,66,40,{align:'center',color:G});
textPair(p,1,'Quy tắc để đổi Attribute','Lấy 5 văn bản train gần nhất trong cùng miền và Entity. Nếu ít nhất 4 ví dụ cùng chọn một Attribute, cập nhật phần sau dấu #.',100,393);
notes(p,'A/O và câu được dùng làm truy vấn với trọng số token 2 cho từng trường A/O và 1 cho câu. Bỏ văn bản trùng câu đích và yêu cầu năm văn bản khác nhau. Các cặp có nhiều Category được giữ để bảo toàn khả năng cùng hợp lệ.', ['docs/final_protocol.md']);
}
{
const p=s(7);title(p,'Các thử nghiệm sau khi chọn BM25',7);
table(p,[['Phương pháp trên dev','Laptop','Restaurant'],['B · prompt gốc + BM25','31,05','67,17'],['Prompt cú pháp + BM25','30,43','65,88'],['B + bộ sửa toàn bộ Category','31,05','66,54'],['B + cặp mới từ checkpoint cú pháp','31,22','67,48']],[636,216,228],{y:198,h:254,size:25,accent:[1]});
caption(p,'Ghép cặp tăng nhẹ cF1 nhưng giảm độ chính xác ở cả hai miền. Khoảng tin cậy của cả hai mức tăng đều chứa 0.',482);
notes(p,'Bộ sửa Category ở Restaurant đổi 22 nhãn, sửa đúng 5 và làm hỏng 8. Phép ghép dùng hai checkpoint đã huấn luyện. Laptop chỉ có 5 bộ đúng trong 26 bộ thêm, Restaurant có 15 trong 37. Lấy mẫu sinh nhiều lần và bỏ phiếu của nchellwig là phương án tham khảo, chưa có kết quả chạy của nhóm.',['reports/experiments/','https://aclanthology.org/2026.semeval-1.6/']);
}
{
const p=s(8);title(p,'Pipeline I học lại hai tọa độ cảm xúc',8);
textPair(p,1,'Đầu vào của hồi quy','Với mỗi bộ B tìm được, ghép câu, cặp Aspect–Opinion và Category sau BM25.',100,183);
textPair(p,2,'Đặc trưng và đầu dự đoán','Encoder FLAN-T5 đóng băng. Ghép hai vector 768 chiều với mã Category; MLP 128 chiều dự đoán Valence và Arousal.',100,307);
textPair(p,3,'Đối chứng I so với B','Cùng ID, số bộ và khóa A/C/O. Mọi thay đổi cF1 trong từng cặp so sánh đều đến từ VA.',100,443);
notes(p,'Đầu MLP dùng GELU, dropout 0,1, hai đầu ra sigmoid, Smooth L1. Tách khoảng 80/20 theo nhóm văn bản trong train để chọn epoch của đầu VA. MeanVA dùng trung bình train chỉ đạt 29,42 và 65,66 khi học riêng. TeamLasse gợi ý thiết kế tách cấu trúc và VA.', ['https://aclanthology.org/2026.semeval-1.273/']);
}
{
const p=s(9);title(p,'Thiết kế phép so sánh riêng và chung',9);
textPair(p,1,'Học riêng','Mỗi miền có một bộ sinh và một đầu VA. B riêng và I riêng dùng cùng kết quả trích xuất trong từng miền.',100,180);
textPair(p,2,'Học chung','Trộn train của hai miền theo tỷ lệ tự nhiên. Một bộ sinh và một đầu VA phục vụ cả Laptop và Restaurant. BM25 vẫn tra theo miền.',100,310);
textPair(p,3,'Đánh giá trên cùng 400 câu dev','Báo cF1 từng miền, micro gộp bộ và macro trung bình hai miền. Dùng seed 42 và 10.000 lần bootstrap ghép cặp theo câu.',100,456);
notes(p,'Chọn checkpoint bộ sinh chung bằng macro cF1 trên hai miền trước BM25. Chọn bước 1.600, dừng ở bước 2.200. Các khoảng tin cậy mô tả biến động theo câu khi giữ nguyên checkpoint, chưa đo biến động khi thay seed.', [local]);
}
{
const p=s(10);title(p,'I chung đạt 53,50 cF1 micro trên dev',10);
table(p,[['Phạm vi chấm','B riêng','I riêng','B chung','I chung'],['Laptop','31,05','31,85','33,26','33,97'],['Restaurant','67,17','69,06','67,47','68,67'],['Micro · 400 câu','51,44','52,86','52,51','53,50'],['Macro · 2 miền','49,11','50,46','50,37','51,32']],[314,187,187,196,196],{y:208,h:252,accent:[3]});
caption(p,'Trong cả hai chế độ, thêm hồi quy VA đều tăng điểm trên từng miền. Mức tăng micro khi học chung là +0,99 điểm.',493);
notes(p,'Micro dùng toàn bộ dự đoán và gold trong hai miền. Macro lấy trung bình hai cF1 miền. I chung có micro cao nhất trong bốn cấu hình, I riêng có điểm Restaurant cao nhất.',[local]);
}
{
const p=s(11);title(p,'Học chung giúp Laptop rõ hơn Restaurant',11);
const img=await fs.readFile(path.join(root,'reports/final/figures/joint_intervals.png'));
p.images.add({blob:new Uint8Array(img),contentType:'image/png',alt:'Khoảng tin cậy 95% của hiệu số I chung trừ I riêng',position:{left:105,top:176,width:1030,height:355},fit:'contain'});
caption(p,'Laptop tăng 2,12 điểm. Restaurant giảm 0,39 điểm trên dev, với khoảng 95% từ −2,82 đến +1,94.',534);
notes(p,'Laptop có khoảng [+0,20; +4,22]. Restaurant có khoảng [−2,82; +1,94]. Micro gộp tăng 0,64 với khoảng [−0,92; +2,23]. Học chung chưa thể kết luận là tốt hơn cho mọi miền.',['scripts/final_figures.py',local]);
}
{
const p=s(12);title(p,'Hồi quy cải thiện cả Valence và Arousal',12);
table(p,[['Học chung trên dev','Bộ khớp','MAE Valence · B → I','MAE Arousal · B → I'],['Laptop','108','0,637 → 0,523','0,756 → 0,562'],['Restaurant','283','0,666 → 0,537','0,796 → 0,668']],[267,148,329,336],{y:200,h:151,size:23});
label(p,'case','“Pretty simple and basic laptop”',100,389,1050,56,34,{color:B,light:true});
label(p,'case-reading','B chung gán 7,00 / 7,00 cho cả hai cụm. I chung đưa “Pretty simple” gần nhãn chuẩn hơn, còn “basic” xa hơn.',100,454,1070,96,28);
notes(p,'MAE thấp hơn là tốt hơn. Ví dụ lap26_asqp_dev_21 có cùng Aspect laptop và Category LAPTOP#GENERAL. Gold lần lượt 6,88 / 6,50 và 6,62 / 6,50. I dự đoán 6,51 / 6,54 và 6,00 / 6,19. MAE chỉ tính trên những bộ đã khớp A/C/O.',[local]);
}
{
const p=s(13);title(p,'Kết quả test của nhóm',13);
label(p,'placeholder-context','Chờ cập nhật sau lượt full của notebook 05 trên Kaggle.',100,177,1080,48,27,{color:G});
table(p,[['Cấu hình','Laptop','Restaurant','Micro','Macro'],['B riêng','—','—','—','—'],['I riêng','—','—','—','—'],['B chung','—','—','—','—'],['I chung','—','—','—','—']],[310,190,200,190,190],{y:244,h:239});
caption(p,'1.000 câu Laptop và 1.000 câu Restaurant. Chấm bốn cấu hình bằng cùng scorer cF1.',505);
notes(p,'Điền từ metrics.json và competition_comparison.csv trong test_results.zip. Dấu gạch là ô dành cho điểm sẽ cập nhật. Giữ nguyên checkpoint, đầu VA và quy tắc truy hồi đã chọn theo dev.', ['docs/final_protocol.md']);
}
{
const p=s(14);title(p,'Đối chiếu với cuộc thi trên test',14);
table(p,[['Hệ thống · Track A, Subtask 3 tiếng Anh','Laptop','Restaurant'],['Baseline BTC · Qwen3-14B','—','—'],['Baseline BTC · Kimi-K2 Thinking','—','—'],['TeamLasse','—','—'],['nchellwig','—','—'],['Nhóm 13 · I chung','—','—']],[666,201,213],{y:187,h:280,size:23,accent:[5]});
caption(p,'Chờ cập nhật cF1 test từng miền từ bảng 8 của bài tổng kết SemEval và kết quả chạy của nhóm.',491);
notes(p,'Hai đại diện minh họa hai hướng nhóm khảo sát. TeamLasse tách hồi quy VA. nchellwig dùng lấy mẫu sinh và tổng hợp theo độ nhất quán. Bảng báo cáo còn dành chỗ cho PALI và Takoyaki. Khi cập nhật, đối chiếu đúng cột tiếng Anh, đúng miền và subtask.',[paper,'https://aclanthology.org/2026.semeval-1.273/','https://aclanthology.org/2026.semeval-1.6/']);
}
{
const p=s(15);title(p,'Các hướng đã khảo sát thêm',15);
textPair(p,1,'Tạo thêm ứng viên','Sinh 5 lần rồi bỏ phiếu theo bộ, giải mã beam để giữ nhiều chuỗi, hoặc tìm trực tiếp đoạn văn bản chứa Aspect và Opinion.',100,184);
textPair(p,2,'Kiểm soát các bộ dự đoán thừa','Học một bộ lọc trên các ứng viên bổ sung trước khi ghép với đầu ra của B.',100,327);
textPair(p,3,'Đưa truy hồi vào đầu vào','Chèn ví dụ BM25 vào prompt trước khi FLAN-T5 sinh bộ. Các hướng trên mới dừng ở khảo sát hoặc thiết kế.',100,450);
notes(p,'Ý tưởng lấy mẫu và bỏ phiếu tham khảo nchellwig. Năm lượt là phương án nhóm cân nhắc. Phép ghép hai checkpoint ở slide 7 có dự đoán và điểm dev riêng.',['docs/research_history.md','https://aclanthology.org/2026.semeval-1.6/']);
}
{
const p=s(16);title(p,'Phân công của nhóm',16);
table(p,[['Thành viên','Triển khai và viết báo cáo','Tỷ lệ'],['TV1','Dữ liệu, scorer, FLAN-T5 và mốc giữa kỳ.','1/3'],['TV2','BM25, đối chứng hậu xử lý và phân tích lỗi cấu trúc.','1/3'],['TV3','Hồi quy VA, học chung, đánh giá và tổng hợp kết quả.','1/3']],[182,740,158],{y:219,h:232,size:25});
caption(p,'Phân công tạm. Cả ba thành viên cùng kiểm tra số liệu và rà soát báo cáo, slide.',490);
notes(p,'Trước khi nộp, nhóm xác nhận tên và phân công thực tế. Phần đóng góp chi tiết được trình bày ở trang 20 của báo cáo.');
}
{
const p=s(17);title(p,'Kết luận trên tập dev',17);
textPair(p,1,'BM25 giúp khôi phục các bộ bị sai Attribute','Với bộ sinh học riêng, số A/C/O khớp tăng từ 92 lên 100 ở Laptop và từ 276 lên 282 ở Restaurant.',100,177);
textPair(p,2,'Đầu VA cải thiện cảm xúc trên cùng danh sách bộ','I chung tăng 0,99 cF1 micro so với B chung. Khoảng tin cậy 95% của mức tăng là [+0,67; +1,33].',100,309);
textPair(p,3,'Lựa chọn chế độ huấn luyện phụ thuộc miền','I chung đạt 33,97 ở Laptop. I riêng đạt 69,06 ở Restaurant. Đánh giá test sẽ kiểm tra lại hai quan sát này.',100,448);
notes(p,'Câu hỏi cho lần báo cáo cuối sau khi có test là lợi ích của hồi quy có lặp lại trên hai miền và liệu đánh đổi giữa học chung, học riêng còn xuất hiện hay không. Các kết quả hiện tại đến từ một seed.',[local]);
}
const target=path.resolve(process.argv[2] || path.join(root,'slides/final/trinh_bay_cuoi_ky_nhom_13.pptx'));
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

