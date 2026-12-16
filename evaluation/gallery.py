import json
def build(root,report,cases,conds,err,pal,zh,ids):
    cols=['miou','mdice','biou','bdice','precision','recall']
    def cells(row):return ''.join('<td>%.3f</td>'%row[k] for k in cols)
    def opts(d):return ''.join(f'<option value="{k}">{v}</option>' for k,v in d.items())
    def colors(keys):return ''.join('<span><i style="background:rgb(%d,%d,%d)"></i>%s</span>'%(*pal[i],zh[i]) for i in keys)
    header='<tr><th>图像条件</th><th>类别 mIoU</th><th>平均 Dice</th><th>整体 IoU</th><th>整体 Dice</th><th>微平均精确率</th><th>微平均召回率</th></tr>'
    summ=''.join(f'<tr><th>{r["setting"]}</th>'+cells(r)+'</tr>' for r in report['summary'])
    details=''.join('<tr><th><a href="comparison/'+r['image']+'__'+r['condition']+'.jpg">'+r['scene']+' · '+r['setting']+'</a></th>'+cells(r)+'</tr>' for r in report['images'])
    page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>服装分割对照实验</title>
<style>
body{margin:0;background:#f4f7fc;color:#172b43;font:16px/1.65 "Microsoft YaHei",sans-serif;font-variant-numeric:tabular-nums}
main{max-width:1160px;margin:auto;padding:30px 24px}h1{font-size:32px;letter-spacing:1px;margin:8px 0}h2{font-size:23px;margin:26px 0 10px}
em{font-style:normal;font-weight:bold;color:#087f8c}p{margin:8px 0 16px;color:#405874}a{color:#1554cb;text-underline-offset:4px}table{border-collapse:collapse;width:100%;white-space:nowrap;background:white}
td,th{padding:9px 15px;text-align:right;border-bottom:1px solid #dde6f2}th:first-child{text-align:left}tr:nth-child(even){background:#edf3fc}thead tr{background:#172b43;color:white}td:nth-child(2){color:#1260c7;font-weight:bold}
.scroll{overflow:auto}select,button{padding:8px 12px;font:inherit;background:white;border:1px solid #b0c2dc;color:#172b43;border-radius:6px;cursor:pointer}
div.controls,section{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:12px 0}button:hover{background:#E6F6F4}
img{width:100%;display:block;border:1px solid #cfdae6}i{display:inline-block;width:13px;height:13px;margin-right:6px;border-radius:3px}section{font-size:14px;gap:14px}
</style><main>
<em>服装语义分割　 /　 5 张照片 × 5 种图像条件</em>
<h1>预测与参考标注的重合程度</h1>
<p>参考轮廓由 AI 根据原图勾画，未经人工复核。分数衡量与参考标注的一致程度，不能作为独立人工真值下的模型准确率。</p>
<div class="scroll"><table><thead>HEADER</thead><tbody>SUMMARY</tbody></table></div>
<p>按条件汇总 5 张图的像素后逐类计分。类别指标区分衣物种类，整体指标将 11 类服装与配饰合为一个前景。两者都排除灰色忽略区域。</p>
<h2>逐图查看预测差异</h2>
<div class="controls"><select id="case" aria-label="场景">CASES</select><select id="cond" aria-label="条件">SETTINGS</select>
<button id="prev">上一组</button><button id="next">下一组</button> <a id="full" target="_blank">打开大图</a>　<a id="err" target="_blank">原尺寸差异图</a></div>
<img id="img" alt="输入、参考标注、模型预测及差异图" src="comparison/01_street_bag__original.jpg">
<section><b>服装类别</b> COLORS</section>
<p id="hint"></p>
<h2>25 组测量明细</h2>
<p>点击第一列查看对应图片。每张图按自身有效类别计算，汇总表按整组像素重新计算。</p>
<div class="scroll"><table><thead>HEADER</thead><tbody>DETAILS</tbody></table></div>
<p><a href="tables/02_25组逐图结果.csv">逐图结果 CSV</a>　<a href="tables/03_分条件分类别.csv">分类别 CSV</a>　<a href="README.md">标注与指标说明</a></p>
<script>
const el=id=>document.getElementById(id),c=el('case'),d=el('cond');
const tips=['逆光下外套下方的短下装类别不清，已排除该区域。注意包带与鞋边。','黑色腰部饰带按腰带标注，鞋子左右与挡住的后脚需要复核。','注意手提包、裤子与上衣细带交界。抬起的脚暂按人物右脚处理。','领带不属于 11 类目标，按忽略处理。注意深色西装与西裤的交界。','领带不计分，腰带可见部分单独标出。注意双手与衣物的交界。'];
function show(){let k=c.value+'__'+d.value;el('img').src=el('full').href='comparison/'+k+'.jpg';el('err').href='error_maps/'+k+'.png';el('hint').textContent='复核提示　'+tips[c.selectedIndex]}
function move(dir){const n=(5*c.selectedIndex+d.selectedIndex+dir+25)%25;c.selectedIndex=Math.floor(n/5);d.selectedIndex=n%5;show()}
el('prev').onclick=()=>move(-1);el('next').onclick=()=>move(1);c.onchange=d.onchange=show;show();
</script></main></html>"""
    for key,val in [('HEADER',header),('SUMMARY',summ),('DETAILS',details),('CASES',opts(cases)),('SETTINGS',opts({k:v[0] for k,v in conds.items()})),('COLORS',colors(ids))]:page=page.replace(key,val)
    (root/'打开评估报告.html').write_text(page,encoding='utf8')
