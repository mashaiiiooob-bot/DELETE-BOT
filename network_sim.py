import asyncio
import json
from collections import defaultdict
from telethon.tl.types import User, Channel, Chat

async def simulate_network(client, me_id):
    dialogs = await client.get_dialogs()
    groups = [d for d in dialogs if getattr(d.entity, 'megagroup', False) or getattr(d.entity, 'broadcast', False)]
    
    # نقشه ارتباطات: کاربر -> گروه‌ها
    user_groups = defaultdict(set)
    group_names = {}
    
    # فقط ۵ گروه اول رو برای جلوگیری از بلاک شدن اسکن می‌کنیم
    for g in groups[:5]:
        try:
            participants = await client.get_participants(g.entity, limit=50)
            group_names[g.id] = g.name
            for p in participants:
                if p.id != me_id:
                    user_groups[p.id].add(g.id)
                    if p.id not in group_names:
                        group_names[p.id] = f"{p.first_name} (@{p.username})" if p.username else p.first_name
        except Exception:
            continue
            
    # پیدا کردن کاربرانی که در بیش از یک گروه با من هستند
    mutual_connections = {uid: groups_list for uid, groups_list in user_groups.items() if len(groups_list) > 1}
    
    # خروجی برای D3.js
    nodes = [{"id": me_id, "name": "You", "group": 0}]
    links = []
    
    for uid, groups_list in mutual_connections.items():
        nodes.append({"id": uid, "name": group_names.get(uid, str(uid)), "group": 1})
        for gid in groups_list:
            links.append({"source": me_id, "target": uid})
            links.append({"source": uid, "target": gid})
            
    for g in groups[:5]:
        if g.id not in [n["id"] for n in nodes]:
            nodes.append({"id": g.id, "name": g.name, "group": 2})
            
    return {"nodes": nodes, "links": links}

async def generate_network_html(client, me_id, token):
    graph_data = await simulate_network(client, me_id)
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>OSINT Network Graph</title>
        <style>
            body {{ margin: 0; background: #0f172a; overflow: hidden; font-family: Tahoma; }}
            svg {{ width: 100vw; height: 100vh; }}
            .node circle {{ stroke: #fff; stroke-width: 2px; }}
            .node text {{ font-size: 10px; fill: #fff; }}
            .link {{ stroke: #475569; stroke-opacity: 0.6; }}
        </style>
        <script src="https://d3js.org/d3.v7.min.js"></script>
    </head>
    <body>
        <svg></svg>
        <script>
            const graph = {json.dumps(graph_data, ensure_ascii=False)};
            const svg = d3.select("svg");
            const width = window.innerWidth, height = window.innerHeight;
            
            const simulation = d3.forceSimulation(graph.nodes)
                .force("link", d3.forceLink(graph.links).id(d => d.id).distance(100))
                .force("charge", d3.forceManyBody().strength(-300))
                .force("center", d3.forceCenter(width / 2, height / 2));
                
            const link = svg.append("g")
                .selectAll("line").data(graph.links).enter().append("line")
                .attr("class", "link").attr("stroke-width", 2);
                
            const node = svg.append("g")
                .selectAll("g").data(graph.nodes).enter().append("g")
                .attr("class", "node");
                
            node.append("circle")
                .attr("r", d => d.id === {me_id} ? 15 : (d.group === 0 ? 10 : 7))
                .attr("fill", d => d.group === 0 ? "#ef4444" : (d.group === 1 ? "#3b82f6" : "#22c55e"));
                
            node.append("text")
                .text(d => d.name)
                .attr("dx", 12)
                .attr("dy", ".35em");
                
            simulation.on("tick", () => {{
                link.attr("x1", d => d.source.x).attr("y1", d => d.source.y)
                    .attr("x2", d => d.target.x).attr("y2", d => d.target.y);
                node.attr("transform", d => `translate(${{d.x}}, ${{d.y}})`);
            }});
        </script>
    </body>
    </html>
    """
    return html
