package com.lettertogether.app;

import android.app.Activity;
import android.app.Instrumentation;
import android.app.NotificationManager;
import android.content.Intent;
import android.os.Bundle;
import android.view.accessibility.AccessibilityNodeInfo;

/** Local Android checks only: no Firebase key, token registration or production mail. */
public final class NotificationInstrumentation extends Instrumentation {
    private boolean firebaseTest;
    private Bundle testArguments;
    private boolean autoPermissionTest;
    @Override public void onCreate(Bundle arguments){super.onCreate(arguments);testArguments=arguments;firebaseTest="true".equals(arguments.getString("firebaseTest"));autoPermissionTest="true".equals(arguments.getString("autoPermissionTest"));start();}
    private AccessibilityNodeInfo find(AccessibilityNodeInfo node,String text){
        if(node==null)return null;
        if(text.equals(String.valueOf(node.getText()))||text.equals(node.getViewIdResourceName()))return node;
        for(int i=0;i<node.getChildCount();i++){AccessibilityNodeInfo found=find(node.getChild(i),text);if(found!=null)return found;}
        return null;
    }
    private AccessibilityNodeInfo waitNode(String text)throws Exception{
        for(int i=0;i<60;i++){AccessibilityNodeInfo found=find(getUiAutomation().getRootInActiveWindow(),text);if(found!=null)return found;Thread.sleep(100);}
        throw new AssertionError("Missing UI: "+text);
    }
    private void check(boolean value,String message){if(!value)throw new AssertionError(message);}
    @Override public void onStart(){
        Bundle result=new Bundle();Activity activity=null;
        try{
            if("true".equals(testArguments.getString("updatePerformanceTest"))){result.putString("stream",UpdatePerformanceCheck.run(getTargetContext(),testArguments));finish(Activity.RESULT_OK,result);return;}
            if(firebaseTest){
                check(PushNotifications.configured(getTargetContext()),"Firebase is not configured");
                check(getTargetContext().getSharedPreferences("mail-notifications",0).getString("key","").isEmpty(),"Use isolated emulator with no production account");
                getTargetContext().getSharedPreferences("mail-notifications",0).edit().putBoolean("consent",true).commit();
                PushNotifications.channel(getTargetContext());
                String token=com.google.android.gms.tasks.Tasks.await(com.google.firebase.messaging.FirebaseMessaging.getInstance().getToken(),60,java.util.concurrent.TimeUnit.SECONDS);
                result.putString("fcm_token",token);
                finish(Activity.RESULT_OK,result);return;
            }
            Intent intent=new Intent(getTargetContext(),MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            activity=startActivitySync(intent);final Activity target=activity;
            java.lang.reflect.Field firstCheck=MainActivity.class.getDeclaredField("firstCheck");firstCheck.setAccessible(true);firstCheck.setBoolean(activity,true);
            check(!PushNotifications.allowed(activity),"Permission must start denied");
            if(autoPermissionTest){
                check(PushNotifications.configured(activity),"Use configured release emulator for auto prompt test");
                android.content.SharedPreferences preferences=activity.getSharedPreferences("mail-notifications",0);
                check(preferences.getString("key","").isEmpty(),"Use emulator with no production identity");
                preferences.edit().putBoolean("asked",true).putBoolean("consent",false).putInt("prompt_version",BuildConfig.VERSION_CODE-1).commit();
                runOnMainSync(()->PushNotifications.session(target,"a".repeat(43)));
                waitNode("Nhận thông báo thư mới?");
                check(preferences.getInt("prompt_version",0)==BuildConfig.VERSION_CODE,"Prompt did not record current version");
                preferences.edit().remove("key").commit();
                waitNode("android:id/button2").performAction(AccessibilityNodeInfo.ACTION_CLICK);
                waitForIdleSync();
                runOnMainSync(()->PushNotifications.session(target,"a".repeat(43)));
                waitForIdleSync();
                check(find(getUiAutomation().getRootInActiveWindow(),"Nhận thông báo thư mới?")==null,"Repeated prompt within same version");
                preferences.edit().remove("key").commit();
                result.putString("stream","Automatic permission prompt after upgrade and no repeat in same version passed; no production registration.\n");
                finish(Activity.RESULT_OK,result);return;
            }
            activity.getSharedPreferences("mail-notifications",0).edit().putBoolean("os-requested",false).commit();
            runOnMainSync(()->PushNotifications.request(target));
            waitNode("Nhận thông báo thư mới?");
            waitNode("android:id/button1").performAction(AccessibilityNodeInfo.ACTION_CLICK);
            waitNode("com.android.permissioncontroller:id/permission_allow_button").performAction(AccessibilityNodeInfo.ACTION_CLICK);
            for(int i=0;i<60&&!PushNotifications.allowed(activity);i++)Thread.sleep(100);
            check(PushNotifications.allowed(activity),"OS permission was not granted");
            String id="remote-12345678-1234-1234-1234-123456789abc";
            PushNotifications.show(activity,id);
            NotificationManager manager=activity.getSystemService(NotificationManager.class);
            check(manager.getActiveNotifications().length==1,"Local notification missing");
            PushNotifications.show(activity,id);
            check(manager.getActiveNotifications().length==1,"Duplicate tag produced duplicate notification");
            check(manager.getActiveNotifications()[0].getNotification().getSmallIcon()!=null,"Small icon missing");
            manager.cancelAll();
            activity.getSharedPreferences("mail-notifications",0).edit().putBoolean("consent",false).commit();
            PushNotifications.show(activity,id);
            check(manager.getActiveNotifications().length==0,"Notification shown without consent");
            result.putString("stream","Permission preprompt + Android dialog, notification channel/icon, deduplication and consent checks passed.\n");
            finish(Activity.RESULT_OK,result);
        }catch(Throwable error){result.putString("stream",error.toString());finish(Activity.RESULT_CANCELED,result);}
        finally{if(activity!=null){final Activity target=activity;runOnMainSync(target::finish);}}
    }
}
