

from notifications.channels.telegram_notification_channel import TelegramNotificacionChannel
from notifications.interfaces.notification_channel import INotificationChannel
from notifications.properties.properties import NotificationChannelBaseProperties, TelegramNotificationProperties
from utils.utils import Utils

class NotificationService:
    
    def __init__(self,properties : NotificationChannelBaseProperties)->None:
        self._channel = self._get_channel(properties)

        
    def _get_channel(self, properties: NotificationChannelBaseProperties):
        
        if isinstance(properties, TelegramNotificationProperties):
            return TelegramNotificacionChannel(properties)
        else: 
            raise(f"{Utils.dateprint()} - Error the communication channel does not exist")
   
    def send_notification(self, title: str, message: str)->None:
        self._channel.send_message(title,message)