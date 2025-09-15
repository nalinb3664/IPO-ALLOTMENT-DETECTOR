"""
Flask single-file app: IPO Allotment Chance Detector
- Dynamic form for multiple IPOs
- Formula used (approximate):
    For an IPO with oversubscription OS and user-applied lots m:
        p_single_lot = min(1, 1/OS)     # approximate chance a single applied lot gets allotted
        P_at_least_one = 1 - (1 - p_single_lot)**m
    If undersubscribed (OS <= 1) then P_at_least_one = 1.
- For multiple IPOs (independent approx):
    P_any = 1 - product(1 - P_i)

Run: python flask_ipo_probability_app.py
Requires: flask (pip install flask)
"""

from flask import Flask, request, jsonify, render_template_string
import math

app = Flask(__name__)

TEMPLATE = '''
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>IPO Allotment Chance Detector</title>
    <link href="https://fonts.googleapis.com/css2?family=Arial&display=swap" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
      :root{--glass: rgba(120,255,255,0.07);--accent: rgba(120,255,255,0.12)}
      html,body{height:100%;margin:0;font-family: Arial, Helvetica, sans-serif;background: linear-gradient(135deg,#000000 5%,#0e2740 60%,#ffffff 100%);color:#FFFF00}
      .container{max-width:1450px;margin:30px auto;padding:28px;background: linear-gradient(180deg, rgba(0,0,8,0), rgba(255,255,255,0));border-radius:16px;box-shadow:0 10px 30px rgba(255,255,255,0.1);backdrop-filter: blur(10px)}
      h1{margin:0 0 8px;font-size:35px;letter-spacing:0.6px}
      p.lead{margin:0 0 20px;color:#39FF14}
      .grid{display:grid;grid-template-columns:1fr 420px;gap:20px}
      .card{background:var(--glass);padding:18px;border-radius:12px}
      .row{display:flex;gap:8px;margin-bottom:8px}
      label{font-size:13px;color:#39FF14;min-width:120px}
      input,select{flex:10;padding:8px;border-radius:5px;border:1px solid rgba(255,255,255,0.06);background:transparent;color:#fff}
      button{background:linear-gradient(90deg,#39FF14,#007ff);border:none;padding:10px 14px;border-radius:10px;color:#086;cursor:pointer;font-weight:600}
      .small{font-size:12px;color:#bcd8ff}
      .ipo-list{max-height:320px;overflow:auto;margin-bottom:12px}
      .ipo-row{display:flex;gap:8px;margin-bottom:8px}
      .ipo-row input{width:100%}
      .controls{display:flex;gap:10px;justify-content:flex-end}
      .result{margin-top:5px;padding:5px;border-radius:10px;background:linear-gradient(180deg, rgba(0,0,0,0.12), rgba(255,255,255,0.02))}
      .high{background:linear-gradient(90deg,#0f6 20%, #08a 120%);color:#ffffff}
      footer{margin-top:5px;color:#ffffff;font-size:13px}
      /* animated background shapes */
      .bg-shape{position:fixed;right:-120px;top:-120px;width:360px;height:360px;border-radius:40%;background:rgba(255,255,255,0.03);transform:rotate(25deg);filter:blur(30px);pointer-events:none}
    </style>
  </head>
  <body>
    <div class="bg-shape"></div>
    <div class="container">
      <h1>IPO Allotment Detector</h1>
      <p class="lead">Enter details for each IPO you've applied to. The app will estimate the probability of getting at least one lot for each IPO and across all IPOs.</p>

      <div class="grid">
        <div>
          <div class="grid">
            <h3>IPOs Applied (add multiple rows)</h3>
            <div class="ipo-list" id="ipo-list">
              <!-- rows inserted here -->
            </div>
            <div style="display:flex;gap:5px;justify-content:space-between">
              <button id="addRow">+ Add IPO</button>
              <div class="controls">
                <button id="calculate">Calculate</button>
              </div>
            </div>
            <div class="small" style="margin-top:12px">Tip: <em>Oversubscription</em> should be entered as a number (e.g. 4 means 4x). If an IPO is undersubscribed enter 1 or less.</div>
          </div>

          <div class="cards" style="margin-top:20px">
            <h3>Results</h3>
            <div id="results-area">
              <div class="result small">Run calculation to see results.</div>
            </div>
          </div>
        </div>

        <div>
          <div class="card">
            <h3>Visuals & Summary</h3>
            <canvas id="barChart" height="250"></canvas>
            <div id="summary" style="margin-top:15px"></div>
          </div>

         
          </div>
        </div>
      </div>

      <footer>Built with ❤️ by NALIN BAHADKAR— enter realistic oversubscription and lots for best estimates.</footer>

    </div>

<script>
// client side dynamic form + Ajax
let counter = 0;
function addRow(data){
  counter += 1;
  const id = 'r' + counter;
  const div = document.createElement('div');
  div.className = 'ipo-row';
  div.id = id;
  div.innerHTML = `
    <input placeholder="IPO name" class="iname" value="${data?.name||''}" />
    <input placeholder="Oversubscription (e.g. 4 for 4x)" class="ios" value="${data?.os||'4'}" />
    <input placeholder="Lots applied (m)" class="ilots" value="${data?.lots||'1'}" />
    <button class="del" title="remove">✕</button>
  `;
  document.getElementById('ipo-list').appendChild(div);
  div.querySelector('.del').onclick = ()=>{div.remove()}
}

document.getElementById('addRow').addEventListener('click',()=>addRow());
// add one default row
addRow({name:'Example IPO',os:'4',lots:'1'});

document.getElementById('calculate').addEventListener('click', async ()=>{
  const rows = Array.from(document.querySelectorAll('.ipo-row'));
  const payload = rows.map(r=>({
    name: r.querySelector('.iname').value || 'IPO',
    oversub: parseFloat(r.querySelector('.ios').value) || 1,
    lots: parseInt(r.querySelector('.ilots').value) || 1
  }));
  const res = await fetch('/calculate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ipos:payload})});
  const data = await res.json();
  renderResults(data);
});

let chart = null;
function renderResults(data){
  const area = document.getElementById('results-area');
  area.innerHTML = '';
  const table = document.createElement('div');
  data.ipos.forEach(ip=>{
    const el = document.createElement('div');
    el.className = 'result small ' + (ip.prob>=0.8? 'high':'');
    el.style.marginBottom='8px';
    el.innerHTML = `<strong>${ip.name}</strong> — P(at least 1 lot): ${(ip.prob*100).toFixed(2)}% <div class="small">oversub: ${ip.oversub} | lots: ${ip.lots}</div>`;
    table.appendChild(el);
  });
  const overall = document.createElement('div');
  overall.className = 'result';
  overall.innerHTML = `<strong>Any IPO allotment</strong> — ${(data.any*100).toFixed(2)}%`;
  table.appendChild(overall);
  area.appendChild(table);

  // chart
  const labels = data.ipos.map(i=>i.name);
  const vals = data.ipos.map(i=>Math.round(i.prob*100));
  const ctx = document.getElementById('barChart').getContext('2d');
  if(chart) chart.destroy();
  chart = new Chart(ctx,{
    type:'bar',
    data:{labels:labels,datasets:[{label:'% chance at least 1 lot',data:vals,backgroundColor:vals.map(v=>v>=80? 'rgba(10,200,120,0.8)':'rgba(70,150,255,0.9)')} ]},
    options:{animation:{duration:800},scales:{y:{beginAtZero:true,max:100}}}
  });

  // summary
  document.getElementById('summary').innerHTML = `<div class="small">Overall probability of getting at least one lot across all IPOs: <strong>${(data.any*100).toFixed(2)}%</strong></div>`;
}
</script>
  </body>
</html>
'''

# Calculation backend
@app.route('/')
def index():
    return render_template_string(TEMPLATE)

@app.route('/calculate', methods=['POST'])
def calculate():
    payload = request.get_json() or {}
    ipos = payload.get('ipos', [])
    results = []
    probs = []
    for ip in ipos:
        name = ip.get('name') or 'IPO'
        try:
            oversub = float(ip.get('oversub', 1))
        except:
            oversub = 1.0
        try:
            lots = int(ip.get('lots', 1))
        except:
            lots = 1
        # formula: p_single_lot = min(1, 1/oversub)
        if oversub <= 1:
            prob = 1.0
        else:
            p_single = 1.0 / oversub
            # ensure p_single in (0,1]
            p_single = max(0.0, min(1.0, p_single))
            prob = 1.0 - (1.0 - p_single) ** lots
            prob = max(0.0, min(1.0, prob))
        results.append({'name':name, 'oversub':oversub, 'lots':lots, 'prob':prob})
        probs.append(prob)
    # probability of at least one allotment across IPOs (assume independence)
    prod_none = 1.0
    for p in probs:
        prod_none *= (1.0 - p)
    any_prob = 1.0 - prod_none
    return jsonify({'ipos': results, 'any': any_prob})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
