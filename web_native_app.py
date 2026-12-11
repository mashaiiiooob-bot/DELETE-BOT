from aiohttp import web
from web_dashboard import DASHBOARD_TOKENS

async def native_app_handler(request):
    token = request.match_info.get('token')
    client = DASHBOARD_TOKENS.get(token)
    if not client:
        return web.Response(text="لینک منقضی شده است.", status=403)

    html = """
    <!DOCTYPE html>
    <html lang="fa" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
        <title>مدیریت چت‌ها</title>
        <script src="https://telegram.org/js/telegram-web-app.js"></script>
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;700&display=swap');
            * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
            body {
                font-family: 'Vazirmatn', sans-serif;
                background: #0f172a;
                color: #f8fafc;
                margin: 0;
                padding: 16px;
                user-select: none;
                overscroll-behavior-y: contain;
            }
            .header { text-align: center; margin-bottom: 16px; }
            .trash-zone {
                height: 80px;
                border: 2px dashed #ef4444;
                border-radius: 12px;
                display: flex;
                align-items: center;
                justify-content: center;
                color: #ef4444;
                font-weight: bold;
                margin-bottom: 16px;
                transition: all 0.3s ease;
            }
            .trash-zone.drag-over {
                background: rgba(239, 68, 68, 0.2);
                border-style: solid;
                transform: scale(1.02);
            }
            .chat-list { display: flex; flex-direction: column; gap: 8px; }
            .chat-item {
                background: #1e293b;
                padding: 12px;
                border-radius: 8px;
                display: flex;
                align-items: center;
                gap: 12px;
                cursor: grab;
                transition: transform 0.2s;
                touch-action: none;
            }
            .chat-item:active { cursor: grabbing; }
            .chat-item.dragging {
                opacity: 0.5;
                transform: scale(0.95);
                box-shadow: 0 8px 16px rgba(0,0,0,0.5);
            }
            .chat-icon { font-size: 20px; }
            .chat-name { flex: 1; font-size: 14px; }
            .delete-btn {
                background: #ef4444;
                color: #fff;
                border: none;
                padding: 6px 12px;
                border-radius: 6px;
                font-size: 12px;
                cursor: pointer;
            }
            .footer { margin-top: 24px; text-align: center; }
            .btn-primary {
                background: #38bdf8;
                color: #0f172a;
                border: none;
                padding: 14px 24px;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
                width: 100%;
                cursor: pointer;
            }
        </style>
    </head>
    <body>
        <div class="header">
            <h2>🗂 مدیریت چت‌ها</h2>
            <p style="font-size: 12px; color: #94a3b8;">برای حذف، چت را بکشید و در سطل زباله رها کنید.</p>
        </div>
        
        <div class="trash-zone" id="trash-zone">
            🗑 سطل زباله (اینجا رها کنید)
        </div>

        <div class="chat-list" id="chat-list">
            <!-- چت‌ها با JS پر می‌شوند -->
        </div>

        <div class="footer">
            <button class="btn-primary" onclick="submitChanges()">💾 ذخیره تغییرات</button>
        </div>

        <script>
            let chats = [
                { id: 1, name: "گروه دوستان", icon: "👥" },
                { id: 2, name: "کانال خبری", icon: "📢" },
                { id: 3, name: "ربات فروشگاه", icon: "🤖" },
                { id: 4, name: "مکالمه خصوصی", icon: "💬" },
                { id: 5, name: "گروه کاری", icon: "👥" },
            ];
            let deletedIds = [];

            const chatList = document.getElementById("chat-list");
            const trashZone = document.getElementById("trash-zone");

            function renderChats() {
                chatList.innerHTML = "";
                chats.forEach(chat => {
                    const el = document.createElement("div");
                    el.className = "chat-item";
                    el.draggable = true;
                    el.dataset.id = chat.id;
                    el.innerHTML = `
                        <span class="chat-icon">${chat.icon}</span>
                        <span class="chat-name">${chat.name}</span>
                        <button class="delete-btn" onclick="deleteChat(${chat.id})">حذف</button>
                    `;
                    // Drag events
                    el.addEventListener("dragstart", handleDragStart);
                    el.addEventListener("dragend", handleDragEnd);
                    chatList.appendChild(el);
                });
            }

            function handleDragStart(e) {
                e.target.classList.add("dragging");
                e.dataTransfer.setData("text/plain", e.target.dataset.id);
            }

            function handleDragEnd(e) {
                e.target.classList.remove("dragging");
            }

            trashZone.addEventListener("dragover", (e) => {
                e.preventDefault();
                trashZone.classList.add("drag-over");
            });

            trashZone.addEventListener("dragleave", () => {
                trashZone.classList.remove("drag-over");
            });

            trashZone.addEventListener("drop", (e) => {
                e.preventDefault();
                trashZone.classList.remove("drag-over");
                const id = parseInt(e.dataTransfer.getData("text/plain"));
                deleteChat(id);
            });

            function deleteChat(id) {
                deletedIds.push(id);
                chats = chats.filter(c => c.id !== id);
                renderChats();
            }

            function submitChanges() {
                Telegram.WebApp.sendData(JSON.stringify({ deleted: deletedIds }));
                Telegram.WebApp.close();
            }

            renderChats();
        </script>
    </body>
    </html>
    """
    return web.Response(text=html, content_type='text/html')
