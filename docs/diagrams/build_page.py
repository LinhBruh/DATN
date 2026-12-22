"""Ghép các sơ đồ SVG thành trang tổng quan docs/index.html.

  python docs/diagrams/build_diagrams.py && python docs/diagrams/build_page.py
"""
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1]
IMG = DOCS / "images"

TEMPLATE = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AirQ – khung dự án đồ án</title>
<meta name="claude:search" content="Trang tổng quan khung dự án đồ án tốt nghiệp giám sát chất lượng không khí realtime. Gồm sơ đồ kiến trúc hybrid AWS và máy local, ba luồng xử lý realtime, batch và hỏi đáp AI, tech stack theo tầng, cấu trúc thư mục, các bước chạy thử và chi phí ước tính. Giống một bản thiết kế kỹ thuật hay README dạng trang.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Spectral:wght@500;600&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
/* VOICE: bản thiết kế kỹ thuật điềm tĩnh, như một bài báo khoa học có hình minh hoạ lớn.
   IDEA: một tờ "design doc" in ra: kết luận trước, hình kiến trúc chiếm trọn khổ, chú thích ở lề.
   PICTURE: sơ đồ kiến trúc AWS + local ở màn hình đầu, sau đó luồng, stack, cấu trúc.
   COLOUR and TYPE: nền trắng, mực #14110f, ultramarine #1d2bd8; Spectral cho tiêu đề, Inter cho chữ.
   LAYOUT: một cột đọc 760px, hình phá khung rộng tới 1240px, bảng gọn, mã có nút Copy. */
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#0d0e18);--ink:light-dark(#14110f,#ecebf2);--muted:light-dark(#5b6170,#a3a6b8);--line:light-dark(#e3e5ea,#262838);--accent:light-dark(#1d2bd8,#8f9bff);--soft:light-dark(#f4f5fb,#161827);--code:light-dark(#f6f6f8,#13141f)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16.5px/1.6 Inter,system-ui,sans-serif;overflow-x:clip}
.band{padding:clamp(28px,4vw,64px) max(5vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
.col{max-width:760px}
h1,h2{font-family:Spectral,Georgia,serif;font-weight:600;line-height:1.08;text-wrap:balance;margin:0}
h1{font-size:clamp(32px,4.6vw,52px);max-width:22ch}
h2{font-size:clamp(26px,3vw,34px);margin-bottom:12px}
h3{font-size:17px;margin:26px 0 6px}
p{margin:0 0 14px}
.lede{font-size:18px;color:var(--muted);max-width:62ch;margin-top:18px}
.facts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0;margin-top:30px;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.facts div{padding:14px 18px 14px 0}
.facts b{display:block;font-family:Spectral,Georgia,serif;font-size:30px;font-weight:600;color:var(--accent);line-height:1.1}
.facts span{font-size:14px;color:var(--muted)}
nav.scroll{display:flex;gap:6px;padding:10px max(5vw,16px);border-bottom:1px solid var(--line);background:var(--bg);white-space:nowrap}
nav a{flex:none;color:var(--ink);text-decoration:none;font-size:14px;font-weight:500;padding:10px 12px;border-radius:8px;min-height:44px;display:inline-flex;align-items:center}
nav a:hover,nav a:focus-visible{background:var(--soft);outline:none;color:var(--accent)}
@media(min-width:900px){nav.scroll{position:sticky;top:0;z-index:5}}
figure{margin:22px 0 0}
.sheet{background:#fff;border:1px solid var(--line);border-radius:14px;overflow-x:auto}
.sheet svg{display:block;width:100%;height:auto;min-width:880px}
.sheet.narrow svg{min-width:640px;max-width:1100px;margin:0 auto}
figcaption{font-size:14px;color:var(--muted);margin-top:10px;max-width:80ch}
.alt{background:var(--soft)}
table{width:100%;border-collapse:collapse;font-size:15px;margin:10px 0 6px}
th,td{text-align:left;padding:10px 12px 10px 0;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:13px;color:var(--muted);font-weight:600}
td.num{text-align:right;white-space:nowrap}
.steps{counter-reset:s;list-style:none;padding:0;margin:0}
.steps li{counter-increment:s;position:relative;padding-left:44px;margin:0 0 22px}
.steps li::before{content:counter(s);position:absolute;left:0;top:0;width:30px;height:30px;border-radius:50%;background:var(--accent);color:var(--bg);font-weight:700;font-size:14px;display:grid;place-items:center}
.code{position:relative;margin-top:8px}
pre{background:var(--code);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin:0;font:13.5px/1.55 "JetBrains Mono",Consolas,monospace}
.copy{position:absolute;top:6px;right:6px;font:600 13px Inter,sans-serif;border:1px solid var(--line);background:var(--bg);color:var(--ink);border-radius:8px;padding:0 12px;min-height:36px;cursor:pointer}
.copy:focus-visible{outline:2px solid var(--accent)}
code{font-family:"JetBrains Mono",Consolas,monospace;font-size:.92em;overflow-wrap:anywhere}
.note{font-size:14px;color:var(--muted)}
pre,.scroll{overflow-x:auto}.scroll a{flex:none}html{scroll-padding-top:72px}
@media(max-width:600px){.facts{grid-template-columns:repeat(2,minmax(0,1fr))}table{font-size:13px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:8em;text-align:start}.stack td::before{content:attr(data-l);float:inline-start;width:7.5em;margin-inline-start:-8em;white-space:normal;color:var(--muted)}.stack td:empty{display:none}}
@media(prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}}
</style><script>new MutationObserver(()=>{for(const c of document.querySelectorAll('.stack td:not([data-l])')){let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}).observe(document,{childList:true,subtree:true})</script></head>
<body>
<header class="band"><div class="wrap">
  <h1>AirQ: giám sát chất lượng không khí realtime, hỏi đáp bằng AI agent chạy local</h1>
  <p class="lede">Khung dự án đồ án tốt nghiệp. Dữ liệu chảy qua AWS (dựng bằng Terraform), được chuẩn hoá thành VN_AQI bằng dbt, định nghĩa metric trong Cube, rồi một LLM 3–4B chạy trên GPU 4GB trả lời câu hỏi tiếng Việt kèm nguồn.</p>
  <div class="facts">
    <div><b>12</b><span>điểm giám sát ở 3 miền</span></div>
    <div><b>3</b><span>luồng: realtime, batch, hỏi đáp</span></div>
    <div><b>4</b><span>công cụ cho agent</span></div>
    <div><b>~15 USD</b><span>mỗi tháng nếu bật AWS 24/7</span></div>
  </div>
  <figure>
    <div class="sheet">__ARCH__</div>
    <figcaption>Khung có logo AWS là phần chạy trên cloud, khung có logo Docker là phần chạy trên máy local. Số trong ô xanh là thứ tự các bước, giải thích ở cuối hình. Đỏ là đường realtime (cảnh báo trong vài giây), xanh dương là đường batch (lịch sử, VN_AQI chuẩn theo NowCast), tím là đường hỏi đáp của agent.</figcaption>
  </figure>
</div></header>

<nav class="scroll" aria-label="Mục lục">
  <a href="#luong">Luồng xử lý</a><a href="#stack">Tech stack</a><a href="#cautruc">Cấu trúc dự án</a><a href="#chay">Chạy thử</a><a href="#chiphi">Chi phí</a><a href="#ghichu">Lưu ý</a>
</nav>

<section class="band" id="luong"><div class="wrap">
  <div class="col">
    <h2>Ba luồng tách biệt, mỗi luồng một nhiệm vụ</h2>
    <p>Hot path chỉ làm việc nhẹ (AQI tức thời, cảnh báo), nên độ trễ chỉ vài giây. Cold path làm phần nặng và chính xác: khử trùng, NowCast 12 giờ, VN_AQI, so sánh với QCVN và WHO. Agent không tự viết SQL mà gọi metric đã định nghĩa sẵn trong Cube, nhờ đó model nhỏ vẫn trả lời đúng số liệu.</p>
  </div>
  <figure><div class="sheet">__FLOW__</div>
  <figcaption>Medallion: bronze (JSON thô trên S3), silver (Iceberg đã làm sạch), gold (bảng metric), serving (Postgres + Cube).</figcaption></figure>
</div></section>

<section class="band alt" id="stack"><div class="wrap">
  <div class="col">
    <h2>Tech stack theo tầng</h2>
    <p>Phần thu thập và lưu trữ đặt trên AWS để lab Terraform và kiến thức DEA-C01. Phần LLM, semantic layer và giao diện chạy local để không tốn chi phí API và giữ dữ liệu trong máy.</p>
  </div>
  <figure><div class="sheet">__STACK__</div></figure>
</div></section>

<section class="band" id="cautruc"><div class="wrap">
  <div class="col">
    <h2>Cấu trúc dự án</h2>
    <p>Mỗi thư mục tương ứng một tầng trong kiến trúc. Code tính VN_AQI viết một lần ở <code>ingestion/common/aqi.py</code>, dùng chung cho Lambda và agent; dbt có bản SQL tương đương dưới dạng macro.</p>
  </div>
  <figure><div class="sheet narrow">__TREE__</div></figure>
</div></section>

<section class="band alt" id="chay"><div class="wrap"><div class="col">
  <h2>Chạy thử từng bước</h2>
  <ol class="steps">
    <li><b>Stack local, chưa cần AWS.</b> Chatbot chạy được ngay: tool "hiện tại" và "dự báo" tự gọi Open-Meteo khi chưa có dữ liệu trên AWS.
      <div class="code"><pre>cp .env.example .env
make up
make models
make ingest-docs</pre><button class="copy" type="button">Copy</button></div>
      <p class="note">Chatbot: localhost:8080 · API: localhost:8000/docs · Cube: localhost:4000 · Grafana: localhost:3000</p></li>
    <li><b>Dựng hạ tầng AWS bằng Terraform.</b>
      <div class="code"><pre>make tf-bootstrap
make tf-init &amp;&amp; make tf-plan &amp;&amp; make tf-apply
make poll-now
make iot-certs &amp;&amp; make simulate</pre><button class="copy" type="button">Copy</button></div></li>
    <li><b>Biến đổi và đồng bộ.</b> dbt chạy trên Athena, sau đó tầng gold được kéo về Postgres cho Cube và Grafana.
      <div class="code"><pre>make dbt-build
make sync</pre><button class="copy" type="button">Copy</button></div></li>
    <li><b>Đánh giá và so sánh model.</b>
      <div class="code"><pre>make test
make eval
LLM_MODEL=qwen3:4b make eval</pre><button class="copy" type="button">Copy</button></div></li>
    <li><b>Dọn dẹp sau mỗi buổi lab.</b>
      <div class="code"><pre>make tf-destroy</pre><button class="copy" type="button">Copy</button></div></li>
  </ol>
</div></div></section>

<section class="band" id="chiphi"><div class="wrap"><div class="col">
  <h2>Chi phí: Kinesis là khoản đáng kể duy nhất</h2>
  <table class="stack">
    <thead><tr><th>Dịch vụ</th><th>Cách dùng</th><th style="text-align:right">USD/tháng (24/7)</th></tr></thead>
    <tbody>
      <tr><td>Kinesis Data Streams</td><td>1 shard provisioned</td><td class="num">11–13</td></tr>
      <tr><td>Firehose</td><td>dynamic partitioning, vài trăm MB</td><td class="num">&lt; 1</td></tr>
      <tr><td>Lambda, EventBridge Scheduler</td><td>vài nghìn lần gọi</td><td class="num">≈ 0</td></tr>
      <tr><td>DynamoDB, SNS, IoT Core</td><td>on-demand, lưu lượng nhỏ</td><td class="num">&lt; 1</td></tr>
      <tr><td>S3 + Athena</td><td>giới hạn 1 GB mỗi query</td><td class="num">&lt; 1</td></tr>
    </tbody>
  </table>
  <p class="note">Số liệu chỉ là ước tính cho ap-southeast-2, hãy kiểm tra lại bằng AWS Pricing Calculator. Terraform đã có sẵn AWS Budget gửi cảnh báo ở mức 50%, 80% và 100%.</p>
</div></div></section>

<section class="band alt" id="ghichu"><div class="wrap"><div class="col">
  <h2>Lưu ý trước khi đưa vào báo cáo</h2>
  <p>Bảng breakpoint VN_AQI và ngưỡng PM2.5 của QCVN 05:2023 trong code được nhập theo QĐ 1459/QĐ-TCMT, nhưng cần đối chiếu lại với văn bản gốc. Dữ liệu Open-Meteo là dữ liệu mô hình CAMS, còn OpenAQ là số đo của trạm thực; agent luôn nêu rõ nguồn. Sơ đồ trên trang này được sinh từ <code>docs/diagrams/build_diagrams.py</code>: sửa nội dung ở đó rồi chạy lại.</p>
</div></div></section>

<script>
{
  for (const b of document.querySelectorAll('.copy')) {
    b.addEventListener('click', async () => {
      const text = b.previousElementSibling.textContent;
      try { await navigator.clipboard.writeText(text); b.textContent = 'Đã copy'; }
      catch (e) { b.textContent = 'Không copy được'; }
      setTimeout(() => { b.textContent = 'Copy'; }, 1600);
    });
  }
}
</script>
</body>
</html>
"""


def main() -> None:
    svg = {n: (IMG / f"{n}.svg").read_text(encoding="utf-8") for n in
           ["architecture", "dataflow", "techstack", "project-structure"]}
    html = (TEMPLATE.replace("__ARCH__", svg["architecture"]).replace("__FLOW__", svg["dataflow"])
            .replace("__STACK__", svg["techstack"]).replace("__TREE__", svg["project-structure"]))
    (DOCS / "index.html").write_text(html, encoding="utf-8")
    print("docs/index.html")


if __name__ == "__main__":
    main()
