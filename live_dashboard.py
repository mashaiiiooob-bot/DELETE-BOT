from aiohttp import web
from live_metrics import get_live_metrics
import json

async def live_dashboard_handler(request):
    html = """
    <!DOCTYPE html>
    <html lang="fa" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>مغز زنده ربات</title>
        <script src="https://d3js.org/d3.v7.min.js"></script>
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;700&display=swap');
            body {
                margin: 0;
                font-family: 'Vazirmatn', sans-serif;
                background: #0f172a;
                color: #f8fafc;
                overflow: hidden;
            }
            #graph-container { width: 100vw; height: 100vh; position: absolute; top: 0; left: 0; }
            .overlay {
                position: absolute;
                top: 20px;
                right: 20px;
                background: rgba(30, 41, 59, 0.8);
                backdrop-filter: blur(10px);
                padding: 20px;
                border-radius: 12px;
                width: 300px;
                box-shadow: 0 8px 32px rgba(0,0,0,0.3);
                border: 1px solid rgba(56, 189, 248, 0.2);
            }
            .metric { margin-bottom: 15px; }
            .metric-label { font-size: 12px; color: #94a3b8; margin-bottom: 4px; }
            .metric-value { font-size: 20px; font-weight: bold; color: #38bdf8; }
            .bar-bg { background: #1e293b; height: 6px; border-radius: 3px; overflow: hidden; }
            .bar-fill { height: 100%; background: #38bdf8; transition: width 0.5s; }
            h1 { color: #38bdf8; font-size: 18px; margin-top: 0; }
            .status-dot {
                display: inline-block; width: 8px; height: 8px; border-radius: 50%;
                background: #22c55e; margin-left: 8px; animation: pulse 2s infinite;
            }
            @keyframes pulse {
                0% { box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.7); }
                70% { box-shadow: 0 0 0 10px rgba(34, 197, 94, 0); }
                100% { box-shadow: 0 0 0 0 rgba(34, 197, 94, 0); }
            }
            .log-box {
                background: #0f172a;
                height: 100px;
                overflow-y: auto;
                padding: 8px;
                border-radius: 6px;
                font-size: 11px;
                font-family: monospace;
                color: #94a3b8;
                margin-top: 10px;
            }
        </style>
    </head>
    <body>
        <div id="graph-container"></div>
        
        <div class="overlay">
            <h1>🧠 مغز زنده ربات <span class="status-dot"></span></h1>
            <div class="metric">
                <div class="metric-label">CPU Usage</div>
                <div class="metric-value" id="cpu">0%</div>
                <div class="bar-bg"><div class="bar-fill" id="cpu-bar" style="width:0%"></div></div>
            </div>
            <div class="metric">
                <div class="metric-label">RAM Usage</div>
                <div class="metric-value" id="ram">0%</div>
                <div class="bar-bg"><div class="bar-fill" id="ram-bar" style="width:0%"></div></div>
            </div>
            <div class="metric">
                <div class="metric-label">Disk Usage</div>
                <div class="metric-value" id="disk">0%</div>
                <div class="bar-bg"><div class="bar-fill" id="disk-bar" style="width:0%"></div></div>
            </div>
            <div class="metric">
                <div class="metric-label">Uptime</div>
                <div class="metric-value" id="uptime">0h 0m</div>
            </div>
            <div class="log-box" id="logs">
                > System initialized...<br>
                > Waiting for data...
            </div>
        </div>

        <script>
            const svg = d3.select("#graph-container").append("svg")
                .attr("width", window.innerWidth)
                .attr("height", window.innerHeight);
            
            const width = window.innerWidth;
            const height = window.innerHeight;

            async function fetchMetrics() {
                try {
                    const resp = await fetch('/api/live_metrics');
                    const data = await resp.json();
                    
                    // Update stats
                    document.getElementById('cpu').innerText = data.cpu.toFixed(1) + '%';
                    document.getElementById('cpu-bar').style.width = data.cpu + '%';
                    document.getElementById('ram').innerText = data.ram.toFixed(1) + '%';
                    document.getElementById('ram-bar').style.width = data.ram + '%';
                    document.getElementById('disk').innerText = data.disk.toFixed(1) + '%';
                    document.getElementById('disk-bar').style.width = data.disk + '%';
                    document.getElementById('uptime').innerText = data.uptime;
                    
                    // Update log
                    const logs = document.getElementById('logs');
                    logs.innerHTML += `> [${data.timestamp}] CPU: ${data.cpu}% | RAM: ${data.ram}%<br>`;
                    logs.scrollTop = logs.scrollHeight;
                    
                    // Update graph if changed
                    if (data.graph && Object.keys(data.graph).length > 0) {
                        renderGraph(data.graph);
                    }
                } catch (e) {
                    console.error(e);
                }
            }

            let simulation = null;
            function renderGraph(graph) {
                const nodes = [];
                const links = [];
                const nodeSet = new Set();
                
                for (const [file, deps] of Object.entries(graph)) {
                    if (!nodeSet.has(file)) {
                        nodes.push({id: file, group: 1});
                        nodeSet.add(file);
                    }
                    deps.forEach(dep => {
                        if (!nodeSet.has(dep)) {
                            nodes.push({id: dep, group: 2});
                            nodeSet.add(dep);
                        }
                        links.push({source: file, target: dep});
                    });
                }
                
                svg.selectAll("*").remove();
                
                const link = svg.append("g")
                    .selectAll("line")
                    .data(links)
                    .enter().append("line")
                    .attr("stroke", "#334155")
                    .attr("stroke-width", 1);
                    
                const node = svg.append("g")
                    .selectAll("circle")
                    .data(nodes)
                    .enter().append("circle")
                    .attr("r", d => d.group === 1 ? 8 : 5)
                    .attr("fill", d => d.group === 1 ? "#38bdf8" : "#64748b");
                    
                const label = svg.append("g")
                    .selectAll("text")
                    .data(nodes)
                    .enter().append("text")
                    .text(d => d.id)
                    .attr("font-size", 10)
                    .attr("fill", "#94a3b8")
                    .attr("dx", 10)
                    .attr("dy", 4);

                simulation = d3.forceSimulation(nodes)
                    .force("link", d3.forceLink(links).id(d => d.id).distance(80))
                    .force("charge", d3.forceManyBody().strength(-200))
                    .force("center", d3.forceCenter(width / 2, height / 2))
                    .on("tick", () => {
                        link.attr("x1", d => d.source.x).attr("y1", d => d.source.y)
                            .attr("x2", d => d.target.x).attr("y2", d => d.target.y);
                        node.attr("cx", d => d.x).attr("cy", d => d.y);
                        label.attr("x", d => d.x).attr("y", d => d.y);
                    });
            }

            // Fetch every 3 seconds
            setInterval(fetchMetrics, 3000);
            fetchMetrics();
        </script>
    </body>
    </html>
    """
    return web.Response(text=html, content_type='text/html')

async def metrics_api_handler(request):
    data = get_live_metrics()
    return web.json_response(data)

def register_live_dashboard(app):
    app.router.add_get("/live", live_dashboard_handler)
    app.router.add_get("/api/live_metrics", metrics_api_handler)
