package com.lettertogether.app;

import com.google.firebase.messaging.FirebaseMessagingService;
import com.google.firebase.messaging.RemoteMessage;

public final class LetterMessagingService extends FirebaseMessagingService {
    @Override public void onNewToken(String token) { PushNotifications.token(this,token); }
    @Override public void onMessageReceived(RemoteMessage message) {
        PushNotifications.show(this,message.getData().get("letterId"),message.getData().get("senderName"));
    }
}
