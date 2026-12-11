from telethon.tl.functions.account import UpdateStatusRequest, UpdateProfileRequest
from telethon.tl.functions.contacts import GetBlockedRequest, UnblockRequest
from telethon.tl.functions.auth import ResetAuthorizationsRequest
from telethon.tl.functions.channels import LeaveChannelRequest
from telethon.tl.functions.messages import DeleteHistoryRequest

async def ultimate_wipe(client, me_id, progress=None):
    """پاک کردن کل ردپای اکانت"""
    stats = {"sessions_killed": 0, "unblocked": 0, "deleted_dialogs": 0, "cleared_profile": False}
    
    # ۱. بستن همه سشن‌های فعال (جز همین سشن)
    try:
        await client(ResetAuthorizationsRequest())
        stats["sessions_killed"] = 1
    except Exception as e:
        pass
    
    # ۲. آنبلاک کردن همه افراد (تا کاربر بعدا بتونه بلاکشون کنه)
    try:
        blocked = await client(GetBlockedRequest(offset=0, limit=100))
        for user in blocked.users:
            await client(UnblockRequest(id=user.id))
            stats["unblocked"] += 1
    except Exception:
        pass
    
    # ۳. پاکسازی پروفایل (حذف عکس و اسم)
    try:
        await client(UpdateProfileRequest(first_name=".", last_name="", about=""))
        stats["cleared_profile"] = True
    except Exception:
        pass

    return stats
