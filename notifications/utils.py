from .models import Notification

def send_notification(recipient, sender, notif_type, message, link=''):
    """Crée une notification — ne notifie pas l'auteur lui-même"""
    if recipient == sender:
        return
    Notification.objects.create(
        recipient  = recipient,
        sender     = sender,
        notif_type = notif_type,
        message    = message,
        link       = link,
    )