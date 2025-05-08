

import asyncio
import telegram
from notifications.interfaces.notification_channel import INotificationChannel
from notifications.properties.properties import TelegramNotificationProperties

class TelegramNotificacionChannel(INotificationChannel):
    def __init__(self,properties : TelegramNotificationProperties) -> None:
        self.chat_id  = properties.chat_id
        self.token =  properties.token
        self.bot = telegram.Bot(self.token)

    async def async_send_message(self, title:str , message: str):
        async with self.bot:
            await self.bot.send_message(text=f'{title}\n{message}', chat_id=self.chat_id)

            
            
    def send_message(self, title: str, message: str):
        asyncio.run(self.async_send_message(title, message))