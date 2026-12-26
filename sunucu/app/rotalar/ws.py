"""Canlı bildirim kanalı (WebSocket)."""

import asyncio

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session

from app.bildirim import bildirim_yoneticisi
from app.guvenlik import token_coz
from app.modeller import Kullanici
from app.veritabani import get_db

router = APIRouter()


@router.websocket("/ws/bildirimler")
async def bildirimler(soket: WebSocket, db: Session = Depends(get_db)):
    await soket.accept()
    # Token adres satırında değil, ilk mesajda gelir; böylece sunucu günlüklerine yazılmaz.
    try:
        ilk = await asyncio.wait_for(soket.receive_json(), timeout=5)
        kimlik = token_coz(str(ilk["token"]))
    except (asyncio.TimeoutError, ValueError, KeyError, TypeError):
        kimlik = None
    except WebSocketDisconnect:
        return
    kullanici = db.get(Kullanici, kimlik) if kimlik is not None else None
    db.close()
    if kullanici is None:
        await soket.close(code=1008)
        return

    bildirim_yoneticisi.ekle(kimlik, soket)
    try:
        await soket.send_json({"tur": "baglandi"})
        while True:
            await soket.receive_text()  # istemci kapanana kadar bekle
    except WebSocketDisconnect:
        pass
    finally:
        bildirim_yoneticisi.cikar(kimlik, soket)
